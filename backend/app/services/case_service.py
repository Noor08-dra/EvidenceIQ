import logging
from typing import List, Optional, Dict, Any
from datetime import datetime
from fastapi import HTTPException, status
from ..schemas.case import CaseCreateRequest, CaseUpdateRequest, CaseResponse
from ..utils.supabase import get_supabase_client, get_supabase_admin_client
from ..utils.config import settings

logger = logging.getLogger("scamshield.cases")


class CaseService:
    """
    Business logic layer for case management.
    Ensures strict user ownership scoping and database persistence via Supabase.
    """

    def __init__(self):
        pass

    def _get_client(self, access_token: Optional[str] = None):
        """Get user-scoped client if token available, or admin client as fallback."""
        if access_token:
            return get_supabase_client(access_token)
        return get_supabase_admin_client()

    async def list_cases(self, user_id: str, access_token: Optional[str] = None) -> List[CaseResponse]:
        """Retrieve all cases belonging strictly to the authenticated user."""
        if not settings.is_supabase_configured:
            return []

        try:
            client = self._get_client(access_token)
            # Query cases filtered by user_id
            response = client.table("cases").select("*").eq("user_id", user_id).order("created_at", desc=True).execute()
            rows = response.data or []
            return [
                CaseResponse(
                    id=row["id"],
                    user_id=row["user_id"],
                    title=row["title"],
                    description=row.get("description"),
                    status=row.get("status", "active"),
                    created_at=row["created_at"],
                    updated_at=row["updated_at"]
                )
                for row in rows
            ]
        except Exception as e:
            logger.error(f"Error listing cases for user {user_id}: {e}", exc_info=True)
            error_str = str(e)
            if "PGRST205" in error_str or "Could not find the table" in error_str:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="Database table 'public.cases' not found in Supabase. Please run the SQL migration (supabase/migrations/20260819000000_initial_schema.sql) in your Supabase SQL Editor."
                )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to retrieve cases: {error_str}"
            )

    async def get_case(self, case_id: str, user_id: str, access_token: Optional[str] = None) -> CaseResponse:
        """
        Retrieve a single case by ID.
        Strictly enforces that the requesting user owns the case.
        """
        if not settings.is_supabase_configured:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Case not found."
            )

        try:
            client = self._get_client(access_token)
            response = client.table("cases").select("*").eq("id", case_id).eq("user_id", user_id).execute()
            rows = response.data or []

            if not rows:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Case not found or access denied."
                )

            row = rows[0]
            return CaseResponse(
                id=row["id"],
                user_id=row["user_id"],
                title=row["title"],
                description=row.get("description"),
                status=row.get("status", "active"),
                created_at=row["created_at"],
                updated_at=row["updated_at"]
            )
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error getting case {case_id} for user {user_id}: {e}", exc_info=True)
            error_str = str(e)
            if "PGRST205" in error_str or "Could not find the table" in error_str:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="Database table 'public.cases' not found in Supabase. Please run the SQL migration in your Supabase SQL Editor."
                )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to fetch case: {error_str}"
            )

    async def create_case(
        self,
        user_id: str,
        payload: CaseCreateRequest,
        access_token: Optional[str] = None
    ) -> CaseResponse:
        """Create a new case under the authenticated user's account."""
        if not settings.is_supabase_configured:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database is not configured."
            )

        try:
            client = self._get_client(access_token)
            case_data = {
                "user_id": user_id,
                "title": payload.title,
                "description": payload.description,
                "status": "active"
            }
            response = client.table("cases").insert(case_data).execute()
            rows = response.data or []

            if not rows:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to create case record in database."
                )

            row = rows[0]
            return CaseResponse(
                id=row["id"],
                user_id=row["user_id"],
                title=row["title"],
                description=row.get("description"),
                status=row.get("status", "active"),
                created_at=row["created_at"],
                updated_at=row["updated_at"]
            )
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error creating case for user {user_id}: {e}", exc_info=True)
            error_str = str(e)
            if "PGRST205" in error_str or "Could not find the table" in error_str:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="Database table 'public.cases' not found in Supabase. Please run the SQL migration in your Supabase SQL Editor."
                )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create case: {error_str}"
            )

    async def update_case(
        self,
        case_id: str,
        user_id: str,
        payload: CaseUpdateRequest,
        access_token: Optional[str] = None
    ) -> CaseResponse:
        """Update an existing case owned by the user."""
        if not settings.is_supabase_configured:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Case not found."
            )

        # Ensure the case exists and is owned by the user
        await self.get_case(case_id, user_id, access_token)

        try:
            client = self._get_client(access_token)
            update_data: Dict[str, Any] = {}
            if payload.title is not None:
                update_data["title"] = payload.title
            if payload.description is not None:
                update_data["description"] = payload.description
            if payload.status is not None:
                update_data["status"] = payload.status

            if not update_data:
                return await self.get_case(case_id, user_id, access_token)

            response = client.table("cases").update(update_data).eq("id", case_id).eq("user_id", user_id).execute()
            rows = response.data or []

            if not rows:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Case not found or update failed."
                )

            row = rows[0]
            return CaseResponse(
                id=row["id"],
                user_id=row["user_id"],
                title=row["title"],
                description=row.get("description"),
                status=row.get("status", "active"),
                created_at=row["created_at"],
                updated_at=row["updated_at"]
            )
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error updating case {case_id} for user {user_id}: {e}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to update case: {str(e)}"
            )

    async def delete_case(self, case_id: str, user_id: str, access_token: Optional[str] = None) -> None:
        """Delete a case owned by the user."""
        if not settings.is_supabase_configured:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Case not found."
            )

        # Ensure the case exists and is owned by the user
        await self.get_case(case_id, user_id, access_token)

        try:
            client = self._get_client(access_token)
            client.table("cases").delete().eq("id", case_id).eq("user_id", user_id).execute()
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error deleting case {case_id} for user {user_id}: {e}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to delete case: {str(e)}"
            )
