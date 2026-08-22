import logging
import os
import re
from typing import Any, Dict, List, Optional
import uuid
from fastapi import HTTPException, UploadFile, status
from ..schemas.evidence import EvidenceResponse
from ..services.case_service import CaseService
from ..utils.config import settings
from ..utils.supabase import get_supabase_admin_client, get_supabase_client

logger = logging.getLogger("evidenceiq.evidence")


class EvidenceService:
    """
    Service layer for evidence ingestion, metadata extraction,
    and storage management (Supabase Storage).
    """

    def __init__(self):
        self.case_service = CaseService()

    @staticmethod
    def _sanitize_filename(file_name: str) -> str:
        base_name = os.path.basename(file_name or "file")
        safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", base_name)
        safe_name = safe_name.strip("._") or "file"

        name, extension = os.path.splitext(safe_name)
        trimmed_name = name[:120] or "file"
        trimmed_extension = extension[:16]
        return f"{trimmed_name}{trimmed_extension}"

    @staticmethod
    def _file_extension(file_name: str) -> str:
        return os.path.splitext(file_name)[1].lower().lstrip(".")

    @staticmethod
    def _to_response(row: Dict[str, Any]) -> EvidenceResponse:
        return EvidenceResponse(
            id=row["id"],
            case_id=row["case_id"],
            user_id=row["user_id"],
            original_filename=row["original_filename"],
            storage_path=row["storage_path"],
            file_type=row.get("file_type", "application/octet-stream"),
            file_size=row.get("file_size", 0),
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    async def _ensure_case_ownership(self, case_id: str, user_id: str, access_token: str) -> None:
        await self.case_service.get_case(case_id=case_id, user_id=user_id, access_token=access_token)

    def _validate_upload(self, file: UploadFile, file_size: int) -> None:
        if file_size <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uploaded file is empty.",
            )

        if file_size > settings.max_evidence_file_size_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=(
                    f"File exceeds maximum allowed size of "
                    f"{settings.MAX_EVIDENCE_FILE_SIZE_MB} MB."
                ),
            )

        original_name = file.filename or ""
        extension = self._file_extension(original_name)
        if extension not in settings.allowed_evidence_extensions:
            raise HTTPException(
                status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                detail=(
                    "Unsupported file type. Allowed extensions: "
                    + ", ".join(sorted(settings.allowed_evidence_extensions))
                ),
            )

        content_type = (file.content_type or "").lower()
        if content_type and content_type != "application/octet-stream":
            if content_type not in settings.allowed_evidence_mime_types:
                raise HTTPException(
                    status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                    detail="Unsupported MIME type for evidence upload.",
                )

    async def list_by_user(
        self,
        user_id: str,
        access_token: str,
        case_id: Optional[str] = None,
    ) -> List[EvidenceResponse]:
        """Retrieve evidence belonging to the authenticated user, optionally filtered by case."""
        if not settings.is_supabase_configured:
            return []

        if case_id:
            await self._ensure_case_ownership(case_id=case_id, user_id=user_id, access_token=access_token)

        try:
            client = get_supabase_client(access_token)
            query = client.table("evidence").select("*").eq("user_id", user_id)
            if case_id:
                query = query.eq("case_id", case_id)
            response = query.order("created_at", desc=True).execute()
            rows = response.data or []
            return [self._to_response(row) for row in rows]
        except HTTPException:
            raise
        except Exception as exc:
            logger.error("Error listing evidence for user %s with case %s: %s", user_id, case_id, exc, exc_info=True)
            error_str = str(exc)
            if "PGRST205" in error_str or "Could not find the table" in error_str:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail=(
                        "Database table 'public.evidence' not found in Supabase. "
                        "Please run the latest SQL migration in your Supabase SQL Editor."
                    ),
                )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to list evidence: {error_str}",
            )

    async def list_by_case(self, case_id: str, user_id: str, access_token: str) -> List[EvidenceResponse]:
        """Retrieve all evidence records associated with a given case."""
        return await self.list_by_user(user_id=user_id, access_token=access_token, case_id=case_id)

    async def upload_evidence(
        self,
        user_id: str,
        access_token: str,
        case_id: str,
        file: UploadFile,
    ) -> EvidenceResponse:
        """Validate and upload evidence file to Supabase Storage and DB."""
        if not settings.is_supabase_configured:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Supabase is not configured on the server.",
            )

        await self._ensure_case_ownership(case_id=case_id, user_id=user_id, access_token=access_token)

        file_bytes = await file.read()
        file_size = len(file_bytes)
        self._validate_upload(file=file, file_size=file_size)

        evidence_id = str(uuid.uuid4())
        safe_name = self._sanitize_filename(file.filename or "file")
        storage_path = f"{user_id}/{case_id}/{evidence_id}_{safe_name}"
        file_type = (file.content_type or "application/octet-stream").lower()

        storage_client = get_supabase_admin_client().storage.from_(settings.EVIDENCE_BUCKET)

        try:
            storage_client.upload(
                storage_path,
                file_bytes,
                {"content-type": file_type, "upsert": "false"},
            )
        except TypeError:
            try:
                storage_client.upload(
                    path=storage_path,
                    file=file_bytes,
                    file_options={"content-type": file_type, "upsert": "false"},
                )
            except Exception as exc:
                logger.error("Storage upload failed for %s: %s", storage_path, exc, exc_info=True)
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail=f"Storage upload failed: {str(exc)}",
                )
        except Exception as exc:
            logger.error("Storage upload failed for %s: %s", storage_path, exc, exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Storage upload failed: {str(exc)}",
            )

        db_client = get_supabase_client(access_token)
        insert_payload = {
            "id": evidence_id,
            "case_id": case_id,
            "user_id": user_id,
            "original_filename": file.filename or safe_name,
            "storage_path": storage_path,
            "file_type": file_type,
            "file_size": file_size,
        }

        try:
            response = db_client.table("evidence").insert(insert_payload).execute()
            rows = response.data or []
            if not rows:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to create evidence record in database.",
                )
            return self._to_response(rows[0])
        except HTTPException:
            try:
                storage_client.remove([storage_path])
            except Exception:
                logger.warning("Failed to cleanup uploaded file after DB insert failure: %s", storage_path)
            raise
        except Exception as exc:
            try:
                storage_client.remove([storage_path])
            except Exception:
                logger.warning("Failed to cleanup uploaded file after DB insert failure: %s", storage_path)
            logger.error("Error creating evidence DB record for %s: %s", evidence_id, exc, exc_info=True)
            error_str = str(exc)
            if "PGRST205" in error_str or "Could not find the table" in error_str:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail=(
                        "Database table 'public.evidence' not found in Supabase. "
                        "Please run the latest SQL migration in your Supabase SQL Editor."
                    ),
                )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to save evidence metadata: {error_str}",
            )

    async def delete_evidence(self, evidence_id: str, user_id: str, access_token: str) -> None:
        """Delete evidence metadata and storage object for an owned evidence item."""
        if not settings.is_supabase_configured:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Supabase is not configured on the server.",
            )

        user_client = get_supabase_client(access_token)
        try:
            response = (
                user_client.table("evidence")
                .select("*")
                .eq("id", evidence_id)
                .eq("user_id", user_id)
                .limit(1)
                .execute()
            )
            rows = response.data or []
        except Exception as exc:
            logger.error("Error fetching evidence %s for deletion: %s", evidence_id, exc, exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to fetch evidence for deletion: {str(exc)}",
            )

        if not rows:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Evidence not found or access denied.",
            )

        row = rows[0]
        storage_path = row.get("storage_path")
        storage_client = get_supabase_admin_client().storage.from_(settings.EVIDENCE_BUCKET)

        if storage_path:
            try:
                storage_client.remove([storage_path])
            except Exception as exc:
                logger.error("Failed to delete storage object %s: %s", storage_path, exc, exc_info=True)
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail=f"Failed to delete evidence file from storage: {str(exc)}",
                )

        try:
            user_client.table("evidence").delete().eq("id", evidence_id).eq("user_id", user_id).execute()
        except Exception as exc:
            logger.error("Failed to delete evidence DB record %s: %s", evidence_id, exc, exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to delete evidence record: {str(exc)}",
            )

    async def get_signed_url(self, evidence_id: str, user_id: str, access_token: str, expires_in: int) -> str:
        """Generate a signed URL for an owned evidence object."""
        if not settings.is_supabase_configured:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Supabase is not configured on the server.",
            )

        client = get_supabase_client(access_token)
        try:
            response = (
                client.table("evidence")
                .select("storage_path")
                .eq("id", evidence_id)
                .eq("user_id", user_id)
                .limit(1)
                .execute()
            )
            rows = response.data or []
        except Exception as exc:
            logger.error("Error fetching evidence %s signed URL: %s", evidence_id, exc, exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to fetch evidence: {str(exc)}",
            )

        if not rows:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Evidence not found or access denied.",
            )

        storage_path = rows[0]["storage_path"]

        try:
            result = get_supabase_admin_client().storage.from_(settings.EVIDENCE_BUCKET).create_signed_url(
                storage_path,
                expires_in,
            )
        except Exception as exc:
            logger.error("Failed to create signed URL for %s: %s", storage_path, exc, exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Failed to generate signed URL: {str(exc)}",
            )

        if isinstance(result, dict):
            signed_url = result.get("signedURL") or result.get("signed_url") or result.get("url")
            if signed_url:
                return signed_url

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Signed URL generation returned an unexpected response.",
        )
