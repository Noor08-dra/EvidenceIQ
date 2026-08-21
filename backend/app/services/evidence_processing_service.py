import io
import json
import logging
import os
from datetime import datetime
from typing import Any, Dict, Optional

from fastapi import HTTPException

from ..schemas.evidence import EvidenceResponse
from ..schemas.evidence_processing import EvidenceProcessingResult
from ..services.case_service import CaseService
from ..utils.config import settings
from ..utils.supabase import get_supabase_admin_client, get_supabase_client

logger = logging.getLogger("scamshield.evidence.processing")


class EvidenceProcessingService:
    """Service layer for downloading and extracting text from evidence files."""

    SUPPORTED_TEXT_TYPES = {"txt", "pdf", "docx", "png", "jpg", "jpeg", "webp"}

    def __init__(self):
        self.case_service = CaseService()

    @staticmethod
    def _parse_datetime(value: Any) -> Optional[datetime]:
        if value is None:
            return None
        if isinstance(value, datetime):
            return value
        if isinstance(value, str):
            try:
                return datetime.fromisoformat(value.replace("Z", "+00:00"))
            except ValueError:
                return None
        return None

    @staticmethod
    def _build_metadata(
        normalized_type: str,
        evidence_record: EvidenceResponse,
        extracted_text: str,
        file_bytes: Optional[bytes] = None,
    ) -> Dict[str, Any]:
        metadata: Dict[str, Any] = {
            "filename": evidence_record.original_filename,
            "file_type": evidence_record.file_type,
            "normalized_type": normalized_type,
            "file_size_bytes": evidence_record.file_size,
            "case_id": evidence_record.case_id,
        }
        if normalized_type == "txt":
            metadata.update({
                "source_type": "text",
                "char_count": len(extracted_text),
                "encoding": "utf-8",
            })
        elif normalized_type == "pdf":
            metadata.update({
                "source_type": "pdf",
                "char_count": len(extracted_text),
            })
        elif normalized_type == "docx":
            metadata.update({
                "source_type": "docx",
                "char_count": len(extracted_text),
            })
        elif normalized_type in {"png", "jpg", "jpeg", "webp"}:
            metadata.update({
                "source_type": "image",
                "char_count": len(extracted_text),
                "ocr_engine": "pytesseract",
            })
        if file_bytes is not None:
            metadata["file_size_bytes"] = len(file_bytes)
        return metadata

    @staticmethod
    def _normalize_evidence_row(row: Dict[str, Any]) -> EvidenceResponse:
        return EvidenceResponse(
            id=str(row["id"]),
            case_id=str(row["case_id"]),
            user_id=str(row["user_id"]),
            original_filename=row["original_filename"],
            storage_path=row["storage_path"],
            file_type=row.get("file_type", "application/octet-stream"),
            file_size=row.get("file_size", 0),
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    @staticmethod
    def _extract_extension(filename: str) -> str:
        return os.path.splitext(filename or "")[1].lower().lstrip(".")

    @staticmethod
    def _normalize_file_type(file_type: str, filename: str) -> str:
        extension = EvidenceProcessingService._extract_extension(filename)
        candidate = (file_type or "").lower()

        if extension in {"jpg", "jpeg", "png", "webp"}:
            return extension
        if extension in {"txt", "pdf", "docx"}:
            return extension
        if "pdf" in candidate:
            return "pdf"
        if "word" in candidate or "docx" in candidate:
            return "docx"
        if candidate == "text/plain" or candidate.startswith("text/"):
            return "txt"
        if candidate.startswith("image/"):
            return extension if extension in {"jpg", "jpeg", "png", "webp"} else "png"
        return extension or candidate or "unknown"

    @staticmethod
    def _bytes_from_download_result(download_result: Any) -> bytes:
        if download_result is None:
            return b""
        if isinstance(download_result, bytes):
            return download_result
        if isinstance(download_result, bytearray):
            return bytes(download_result)
        if isinstance(download_result, memoryview):
            return download_result.tobytes()
        if hasattr(download_result, "content"):
            content = download_result.content
            if isinstance(content, bytes):
                return content
        if isinstance(download_result, dict):
            for key in ("data", "content", "body"):
                value = download_result.get(key)
                if isinstance(value, bytes):
                    return value
        raise TypeError("Unsupported storage download response type.")

    async def _get_evidence_for_user(
        self,
        evidence_id: str,
        user_id: str,
        access_token: str,
    ) -> EvidenceResponse:
        if not settings.is_supabase_configured:
            raise HTTPException(
                status_code=500,
                detail="Supabase is not configured on the server.",
            )

        try:
            client = get_supabase_client(access_token)
            response = (
                client.table("evidence")
                .select("*")
                .eq("id", evidence_id)
                .eq("user_id", user_id)
                .limit(1)
                .execute()
            )
            rows = response.data or []
        except Exception as exc:
            logger.error("Failed to fetch evidence %s: %s", evidence_id, exc, exc_info=True)
            raise HTTPException(status_code=500, detail=f"Failed to fetch evidence record: {str(exc)}")

        if not rows:
            raise HTTPException(status_code=404, detail="Evidence not found or access denied.")

        evidence = self._normalize_evidence_row(rows[0])
        await self.case_service.get_case(
            case_id=evidence.case_id,
            user_id=user_id,
            access_token=access_token,
        )
        return evidence

    async def _save_processing_result(
        self,
        result: EvidenceProcessingResult,
        user_id: str,
        access_token: str,
    ) -> EvidenceProcessingResult:
        if not settings.is_supabase_configured:
            raise HTTPException(status_code=500, detail="Supabase is not configured on the server.")

        created_at = result.created_at or datetime.utcnow()
        payload = {
            "evidence_id": result.evidence_id,
            "user_id": user_id,
            "extraction_method": result.extraction_method,
            "extraction_status": result.extraction_status,
            "extracted_text": result.extracted_text or "",
            "normalized_metadata": result.normalized_metadata or {},
            "error_message": result.error_message,
            "created_at": created_at.isoformat(),
        }

        try:
            client = get_supabase_client(access_token)
            response = client.table("evidence_processing_results").insert(payload).execute()
            rows = response.data or []
            if rows:
                row = rows[0]
                result.id = row.get("id")
                result.created_at = self._parse_datetime(row.get("created_at")) or created_at
                result.extracted_at = result.created_at
        except Exception as exc:
            logger.error("Failed to persist processing result for evidence %s: %s", result.evidence_id, exc, exc_info=True)
            raise HTTPException(status_code=500, detail=f"Failed to save processing result: {str(exc)}")

        return result

    async def get_processing_result(
        self,
        evidence_id: str,
        user_id: str,
        access_token: str,
    ) -> EvidenceProcessingResult:
        await self._get_evidence_for_user(evidence_id=evidence_id, user_id=user_id, access_token=access_token)

        try:
            client = get_supabase_client(access_token)
            response = (
                client.table("evidence_processing_results")
                .select("*")
                .eq("evidence_id", evidence_id)
                .eq("user_id", user_id)
                .order("created_at", desc=True)
                .limit(1)
                .execute()
            )
            rows = response.data or []
        except Exception as exc:
            logger.error("Failed to fetch processing result for evidence %s: %s", evidence_id, exc, exc_info=True)
            raise HTTPException(status_code=500, detail=f"Failed to fetch processing result: {str(exc)}")

        if not rows:
            raise HTTPException(status_code=404, detail="No processing result found for this evidence item.")

        row = rows[0]
        evidence_record = await self._get_evidence_for_user(evidence_id=evidence_id, user_id=user_id, access_token=access_token)
        metadata = row.get("normalized_metadata") or {}
        if not isinstance(metadata, dict):
            metadata = json.loads(metadata) if isinstance(metadata, str) else {}

        created_at = self._parse_datetime(row.get("created_at"))
        return EvidenceProcessingResult(
            id=row.get("id"),
            evidence_id=evidence_record.id,
            filename=evidence_record.original_filename,
            file_type=evidence_record.file_type,
            extracted_text=row.get("extracted_text") or "",
            extraction_method=row.get("extraction_method") or "stored_result",
            extraction_status=row.get("extraction_status") or "failed",
            normalized_metadata=metadata,
            error_message=row.get("error_message"),
            created_at=created_at,
            extracted_at=created_at,
        )

    def _download_storage_object(self, storage_path: str) -> bytes:
        bucket = get_supabase_admin_client().storage.from_(settings.EVIDENCE_BUCKET)
        try:
            downloaded = bucket.download(storage_path)
        except Exception as exc:
            error_str = str(exc)
            if "404" in error_str or "not found" in error_str.lower():
                raise HTTPException(status_code=404, detail="Evidence file not found in storage.")
            raise HTTPException(status_code=502, detail=f"Failed to download evidence file: {str(exc)}")

        file_bytes = self._bytes_from_download_result(downloaded)
        if not file_bytes:
            raise HTTPException(status_code=400, detail="Evidence file is empty.")
        return file_bytes

    @staticmethod
    def _extract_txt(file_bytes: bytes) -> str:
        try:
            return file_bytes.decode("utf-8").strip()
        except UnicodeDecodeError:
            return file_bytes.decode("utf-8", errors="replace").strip()

    @staticmethod
    def _extract_pdf(file_bytes: bytes) -> str:
        try:
            import fitz
        except ImportError as exc:
            raise HTTPException(status_code=503, detail="PyMuPDF is not installed on the backend.") from exc

        try:
            document = fitz.open(stream=file_bytes, filetype="pdf")
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Invalid or corrupted PDF file: {str(exc)}") from exc

        chunks = []
        try:
            for page in document:
                text = page.get_text()
                if text:
                    chunks.append(text)
        finally:
            document.close()
        return "\n".join(chunk.strip() for chunk in chunks if chunk).strip()

    @staticmethod
    def _extract_docx(file_bytes: bytes) -> str:
        try:
            from docx import Document
        except ImportError as exc:
            raise HTTPException(status_code=503, detail="python-docx is not installed on the backend.") from exc

        try:
            document = Document(io.BytesIO(file_bytes))
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Invalid DOCX file: {str(exc)}") from exc

        paragraphs = [para.text.strip() for para in document.paragraphs if para.text.strip()]
        return "\n".join(paragraphs).strip()

    @staticmethod
    def _extract_image_ocr(file_bytes: bytes) -> str:
        try:
            from PIL import Image
        except ImportError as exc:
            raise HTTPException(status_code=503, detail="Pillow is not installed on the backend.") from exc

        try:
            import pytesseract
        except ImportError as exc:
            raise HTTPException(status_code=503, detail="pytesseract is not installed on the backend.") from exc

        try:
            image = Image.open(io.BytesIO(file_bytes))
            image.load()
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Invalid image file: {str(exc)}") from exc

        try:
            text = pytesseract.image_to_string(image)
        except Exception as exc:
            raise HTTPException(status_code=500, detail=f"OCR failed: {str(exc)}") from exc

        return text.strip()

    def _extract_text_by_type(self, normalized_type: str, file_bytes: bytes) -> tuple[str, str, str]:
        if normalized_type == "txt":
            return self._extract_txt(file_bytes), "text_decode", "success"
        if normalized_type == "pdf":
            return self._extract_pdf(file_bytes), "pdf_text_layer", "success"
        if normalized_type == "docx":
            return self._extract_docx(file_bytes), "docx_paragraphs", "success"
        if normalized_type in {"png", "jpg", "jpeg", "webp"}:
            return self._extract_image_ocr(file_bytes), "ocr", "success"
        return "", "unsupported", "unsupported"

    async def process_evidence(
        self,
        evidence_id: str,
        user_id: str,
        access_token: str,
        evidence: Optional[EvidenceResponse] = None,
    ) -> EvidenceProcessingResult:
        evidence_record = evidence or await self._get_evidence_for_user(evidence_id, user_id, access_token)
        normalized_type = self._normalize_file_type(evidence_record.file_type, evidence_record.original_filename)
        now = datetime.utcnow()

        if normalized_type not in self.SUPPORTED_TEXT_TYPES:
            result = EvidenceProcessingResult(
                evidence_id=evidence_record.id,
                filename=evidence_record.original_filename,
                file_type=normalized_type,
                extracted_text="",
                extraction_method="unsupported",
                extraction_status="unsupported",
                normalized_metadata=self._build_metadata(normalized_type, evidence_record, ""),
                error_message="Unsupported evidence file type for text extraction.",
                created_at=now,
                extracted_at=now,
            )
            return await self._save_processing_result(result, user_id=user_id, access_token=access_token)

        try:
            file_bytes = self._download_storage_object(evidence_record.storage_path)
        except HTTPException as exc:
            result = EvidenceProcessingResult(
                evidence_id=evidence_record.id,
                filename=evidence_record.original_filename,
                file_type=normalized_type,
                extracted_text="",
                extraction_method="storage_download",
                extraction_status="failed",
                normalized_metadata=self._build_metadata(normalized_type, evidence_record, "", file_bytes=b""),
                error_message=exc.detail if isinstance(exc.detail, str) else "Failed to download evidence file.",
                created_at=now,
                extracted_at=now,
            )
            return await self._save_processing_result(result, user_id=user_id, access_token=access_token)

        try:
            extracted_text, extraction_method, extraction_status = self._extract_text_by_type(normalized_type, file_bytes)
        except HTTPException as exc:
            result = EvidenceProcessingResult(
                evidence_id=evidence_record.id,
                filename=evidence_record.original_filename,
                file_type=normalized_type,
                extracted_text="",
                extraction_method="extractor_error",
                extraction_status="failed",
                normalized_metadata=self._build_metadata(normalized_type, evidence_record, "", file_bytes=file_bytes),
                error_message=exc.detail if isinstance(exc.detail, str) else "Evidence extraction failed.",
                created_at=now,
                extracted_at=now,
            )
            return await self._save_processing_result(result, user_id=user_id, access_token=access_token)

        if not extracted_text.strip():
            result = EvidenceProcessingResult(
                evidence_id=evidence_record.id,
                filename=evidence_record.original_filename,
                file_type=normalized_type,
                extracted_text="",
                extraction_method=extraction_method,
                extraction_status="failed",
                normalized_metadata=self._build_metadata(normalized_type, evidence_record, "", file_bytes=file_bytes),
                error_message="No text could be extracted from the evidence file.",
                created_at=now,
                extracted_at=now,
            )
            return await self._save_processing_result(result, user_id=user_id, access_token=access_token)

        result = EvidenceProcessingResult(
            evidence_id=evidence_record.id,
            filename=evidence_record.original_filename,
            file_type=normalized_type,
            extracted_text=extracted_text,
            extraction_method=extraction_method,
            extraction_status=extraction_status,
            normalized_metadata=self._build_metadata(normalized_type, evidence_record, extracted_text, file_bytes=file_bytes),
            error_message=None,
            created_at=now,
            extracted_at=now,
        )
        return await self._save_processing_result(result, user_id=user_id, access_token=access_token)
