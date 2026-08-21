import asyncio
from unittest.mock import AsyncMock

from app.services.evidence_service import EvidenceService


class _FakeTable:
    def __init__(self, rows):
        self._rows = rows

    def select(self, *_args, **_kwargs):
        return self

    def eq(self, column, value):
        if column == "user_id":
            self._rows = [row for row in self._rows if row["user_id"] == value]
        elif column == "case_id":
            self._rows = [row for row in self._rows if row["case_id"] == value]
        return self

    def order(self, *_args, **_kwargs):
        return self

    def execute(self):
        class _Result:
            data = self._rows

        return _Result()


class _FakeClient:
    def __init__(self, rows):
        self._rows = rows

    def table(self, name):
        return _FakeTable(self._rows)


def test_list_by_user_filters_to_authenticated_user(monkeypatch):
    service = EvidenceService()
    rows = [
        {
            "id": "e1",
            "case_id": "c1",
            "user_id": "user-1",
            "original_filename": "a.txt",
            "storage_path": "user-1/c1/e1_a.txt",
            "file_type": "text/plain",
            "file_size": 8,
            "created_at": "2024-01-01T00:00:00Z",
            "updated_at": "2024-01-01T00:00:00Z",
        },
        {
            "id": "e2",
            "case_id": "c2",
            "user_id": "user-2",
            "original_filename": "b.txt",
            "storage_path": "user-2/c2/e2_b.txt",
            "file_type": "text/plain",
            "file_size": 9,
            "created_at": "2024-01-01T00:00:00Z",
            "updated_at": "2024-01-01T00:00:00Z",
        },
    ]

    monkeypatch.setattr("app.services.evidence_service.get_supabase_client", lambda token: _FakeClient(rows))
    monkeypatch.setattr(service, "_ensure_case_ownership", AsyncMock())

    result = asyncio.run(service.list_by_user(user_id="user-1", access_token="token-1"))

    assert [item.id for item in result] == ["e1"]
    assert all(item.user_id == "user-1" for item in result)


def test_list_by_user_can_filter_case_id(monkeypatch):
    service = EvidenceService()
    rows = [
        {
            "id": "e1",
            "case_id": "c1",
            "user_id": "user-1",
            "original_filename": "a.txt",
            "storage_path": "user-1/c1/e1_a.txt",
            "file_type": "text/plain",
            "file_size": 8,
            "created_at": "2024-01-01T00:00:00Z",
            "updated_at": "2024-01-01T00:00:00Z",
        },
        {
            "id": "e2",
            "case_id": "c2",
            "user_id": "user-1",
            "original_filename": "b.txt",
            "storage_path": "user-1/c2/e2_b.txt",
            "file_type": "text/plain",
            "file_size": 9,
            "created_at": "2024-01-01T00:00:00Z",
            "updated_at": "2024-01-01T00:00:00Z",
        },
    ]

    monkeypatch.setattr("app.services.evidence_service.get_supabase_client", lambda token: _FakeClient(rows))
    monkeypatch.setattr(service, "_ensure_case_ownership", AsyncMock())

    result = asyncio.run(service.list_by_user(user_id="user-1", access_token="token-1", case_id="c2"))

    assert [item.id for item in result] == ["e2"]
