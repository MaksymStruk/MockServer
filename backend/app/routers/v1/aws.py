"""Amazon API Gateway ApiKey endpoints (локальна реалізація на SQLite)."""

from fastapi import APIRouter, Depends, status, Response
from sqlalchemy.orm import Session

from backend.app.db.database import get_db_session
from backend.app.schemas.aws import (
    ApiKeyCreateRequest,
    ApiKeyUpdateRequest,
    CreateApiKeyResponse,
    GetApiKeyResponse,
    UpdateApiKeyResponse,
)
from backend.app.services.aws_service import AwsService


router = APIRouter(
    prefix="/aws",
    tags=["AmazonAPIGateway"],
)


def get_aws_service(db: Session = Depends(get_db_session)) -> AwsService:
    return AwsService(db)


@router.get("/", status_code=status.HTTP_200_OK)
async def check():
    return "Success"


@router.post(
    "/apikeys",
    response_model=CreateApiKeyResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_api_key(
    payload: ApiKeyCreateRequest,
    service: AwsService = Depends(get_aws_service),
):
    """
    CreateApiKey (POST /apikeys)
    """
    return service.create_api_key(payload)


@router.get(
    "/apikeys/{api_key_id}",
    response_model=GetApiKeyResponse,
    status_code=status.HTTP_200_OK,
)
async def get_api_key(
    api_key_id: str,
    includeValue: bool = True,
    service: AwsService = Depends(get_aws_service),
):
    """
    GetApiKey (GET /apikeys/{api_Key})
    """
    return service.get_api_key(api_key_id, include_value=includeValue)


@router.patch(
    "/apikeys/{api_key_id}",
    response_model=UpdateApiKeyResponse,
    status_code=status.HTTP_200_OK,
)
async def update_api_key(
    api_key_id: str,
    payload: ApiKeyUpdateRequest,
    service: AwsService = Depends(get_aws_service),
):
    """
    UpdateApiKey (PATCH /apikeys/{api_Key})
    """
    return service.update_api_key(api_key_id, payload)


@router.delete(
    "/apikeys/{api_key_id}",
    status_code=status.HTTP_202_ACCEPTED,
)
async def delete_api_key(
    api_key_id: str,
    service: AwsService = Depends(get_aws_service),
):
    """
    DeleteApiKey (DELETE /apikeys/{api_Key})
    """
    service.delete_api_key(api_key_id)
    return Response(status_code=status.HTTP_202_ACCEPTED)

