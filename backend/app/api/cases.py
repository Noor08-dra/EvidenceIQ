from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from ..schemas.case import CaseCreateRequest, CaseUpdateRequest, CaseResponse, CaseListResponse
from ..services.case_service import CaseService
from ..utils.auth import get_current_user, AuthenticatedUser

router = APIRouter(prefix="/cases", tags=["Cases"])
case_service = CaseService()


@router.get("", response_model=CaseListResponse)
async def list_cases(current_user: AuthenticatedUser = Depends(get_current_user)):
    """
    Retrieve all cases belonging strictly to the authenticated user.
    """
    items = await case_service.list_cases(
        user_id=current_user.id,
        access_token=current_user.access_token
    )
    return CaseListResponse(items=items, total=len(items))


@router.post("", response_model=CaseResponse, status_code=status.HTTP_201_CREATED)
async def create_case(
    payload: CaseCreateRequest,
    current_user: AuthenticatedUser = Depends(get_current_user)
):
    """
    Create a new fraud investigation case for the authenticated user.
    """
    return await case_service.create_case(
        user_id=current_user.id,
        payload=payload,
        access_token=current_user.access_token
    )


@router.get("/{case_id}", response_model=CaseResponse)
async def get_case(
    case_id: str,
    current_user: AuthenticatedUser = Depends(get_current_user)
):
    """
    Retrieve details for a specific case owned by the authenticated user.
    """
    return await case_service.get_case(
        case_id=case_id,
        user_id=current_user.id,
        access_token=current_user.access_token
    )


@router.patch("/{case_id}", response_model=CaseResponse)
async def update_case(
    case_id: str,
    payload: CaseUpdateRequest,
    current_user: AuthenticatedUser = Depends(get_current_user)
):
    """
    Update a case owned by the authenticated user.
    """
    return await case_service.update_case(
        case_id=case_id,
        user_id=current_user.id,
        payload=payload,
        access_token=current_user.access_token
    )


@router.delete("/{case_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_case(
    case_id: str,
    current_user: AuthenticatedUser = Depends(get_current_user)
):
    """
    Delete a case owned by the authenticated user.
    """
    await case_service.delete_case(
        case_id=case_id,
        user_id=current_user.id,
        access_token=current_user.access_token
    )
    return None
