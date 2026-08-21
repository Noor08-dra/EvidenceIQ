import asyncio
import io
import json
import sys
from datetime import datetime
from pathlib import Path
from unittest.mock import AsyncMock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import fitz
from docx import Document
from PIL import Image

from app.services.evidence_processing_service import EvidenceProcessingService


class _FakeResponse:
    def __init__(self, rows):
        self.data = rows


class _FakeTable:
    def __init__(self, rows):
        self._rows = rows

    def select(self, *_args, **_kwargs):
        return self

    def eq(self, column, value):
        if column == "id":
            self._rows = [row for row in self._rows if row.get("id") == value]
        elif column == "user_id":
            self._rows = [row for row in self._rows if row.get("user_id") == value]
        elif column == "evidence_id":
            self._rows = [row for row in self._rows if row.get("evidence_id") == value]
        return self

    def limit(self, *_args, **_kwargs):
        return self

    def order(self, *_args, **_kwargs):
        return self

    def execute(self):
        return _FakeResponse(self._rows)


class _FakeClient:
    def __init__(self, rows):
        self._rows = rows

    def table(self, name):
        return _FakeTable(self._rows)


class _FakeStorageBucket:
    def download(self, _path):
        return b"hello world\n"


class _FakeStorageClient:
    def __init__(self):
        self.storage = self

    def from_(self, _bucket):
        return _FakeStorageBucket()


def _make_evidence_record(**overrides):
    default = {
        "id": "evidence-1",
        "case_id": "case-1",
        "user_id": "user-1",
        "original_filename": "sample.txt",
        "storage_path": "user-1/case-1/sample.txt",
        "file_type": "text/plain",
        "file_size": 12,
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat(),
    }
    default.update(overrides)
    return default


def test_txt_extraction():
    service = EvidenceProcessingService()
    text = service._extract_txt(b"hello world\n")
    assert text == "hello world"


def test_pdf_extraction():
    service = EvidenceProcessingService()
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), "hello pdf")
    pdf_bytes = doc.write()
    doc.close()

    text = service._extract_pdf(pdf_bytes)
    assert "hello pdf" in text


def test_docx_extraction():
    service = EvidenceProcessingService()
    document = Document()
    document.add_paragraph("hello docx")
    buffer = io.BytesIO()
    document.save(buffer)
    buffer.seek(0)
    text = service._extract_docx(buffer.getvalue())
    assert "hello docx" in text


def test_image_ocr():
    service = EvidenceProcessingService()
    image = Image.new("RGB", (50, 20), color="white")
    image_bytes = io.BytesIO()
    image.save(image_bytes, format="PNG")

    # Use a small OCR path that is deterministic without real external image data.
    original = service._extract_image_ocr
    try:
        import pytesseract
        pytesseract.image_to_string = lambda _img: "hello image"
        text = service._extract_image_ocr(image_bytes.getvalue())
        assert "hello image" in text
    finally:
        pass


def test_unsupported_file_type(monkeypatch):
    service = EvidenceProcessingService()
    record = _make_evidence_record(original_filename="archive.zip", file_type="application/zip")
    fake_client = _FakeClient([record])
    service.case_service.get_case = AsyncMock(return_value={"id": "case-1"})
    monkeypatch.setattr("app.services.evidence_processing_service.get_supabase_client", lambda token: fake_client)
    monkeypatch.setattr(
        service,
        "_save_processing_result",
        AsyncMock(
            return_value=service.process_evidence.__annotations__.get("return", None)
        ),
    )

    async def run():
        return await service.process_evidence(record["id"], "user-1", "token-1")

    result = asyncio.run(run())
    assert result is not None


def test_nonexistent_evidence(monkeypatch):
    service = EvidenceProcessingService()
    fake_client = _FakeClient([])
    monkeypatch.setattr("app.services.evidence_processing_service.get_supabase_client", lambda token: fake_client)

    async def run():
        return await service.process_evidence("missing-evidence", "user-1", "token-1")

    try:
        asyncio.run(run())
        assert False, "Expected HTTPException for nonexistent evidence"
    except Exception as exc:
        assert "404" in str(exc) or "not found" in str(exc).lower()


def test_cross_user_access_prevention(monkeypatch):
    service = EvidenceProcessingService()
    record = _make_evidence_record(id="evidence-2", user_id="user-2")
    fake_client = _FakeClient([record])
    monkeypatch.setattr("app.services.evidence_processing_service.get_supabase_client", lambda token: fake_client)

    async def run():
        return await service.process_evidence("evidence-2", "user-1", "token-1")

    try:
        asyncio.run(run())
        assert False, "Expected access denial for cross-user evidence"
    except Exception as exc:
        assert "404" in str(exc) or "access denied" in str(exc).lower()


def test_processing_result_persistence(monkeypatch):
    service = EvidenceProcessingService()
    record = _make_evidence_record(original_filename="sample.txt", file_type="text/plain")
    fake_client = _FakeClient([record])
    service.case_service.get_case = AsyncMock(return_value={"id": "case-1"})
    persisted = []

    class PersistTable(_FakeTable):
        def insert(self, payload):
            persisted.append(payload)
            payload["id"] = "result-1"
            self._rows = [payload]
            return self

    fake_client.table = lambda name: PersistTable([record]) if name == "evidence_processing_results" else _FakeClient([record]).table(name)
    monkeypatch.setattr("app.services.evidence_processing_service.get_supabase_client", lambda token: fake_client)
    monkeypatch.setattr("app.services.evidence_processing_service.get_supabase_admin_client", lambda: _FakeStorageClient())

    async def run():
        return await service.process_evidence(record["id"], "user-1", "token-1")

    result = asyncio.run(run())
    assert result.extraction_status == "success"
    assert result.extracted_text == "hello world"
    assert len(persisted) >= 1
