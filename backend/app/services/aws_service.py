"""Service layer for AWS API Gateway ApiKey operations."""

from typing import List

from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select

from backend.app.models.aws import AwsApiKeys
from backend.app.schemas.aws import (
    ApiKeyCreateRequest,
    ApiKeyUpdateRequest,
    CreateApiKeyResponse,
    GetApiKeyResponse,
    UpdateApiKeyResponse,
    ApiKeyBodyResponse,
)


class AwsService:
    def __init__(self, db: Session):
        self.db = db

    # ---------- Helpers ----------

    def _format_stage_keys_for_storage(self, stage_keys: List[dict] | None):
        # зберігаємо як list[dict] у JSON-колонці
        return stage_keys or []

    def _format_stage_keys_for_response(self, stage_keys_json) -> List[str]:
        # у відповіді AWS повертає ["restApiId/stageName"]
        if not stage_keys_json:
            return []
        formatted: List[str] = []
        for sk in stage_keys_json:
            rest_api_id = sk.get("restApiId")
            stage_name = sk.get("stageName")
            if rest_api_id and stage_name:
                formatted.append(f"{rest_api_id}/{stage_name}")
        return formatted

    def _to_response_model(self, api_key: AwsApiKeys) -> ApiKeyBodyResponse:
        return ApiKeyBodyResponse(
            createdDate=api_key.createdDate,
            customerId=api_key.customerId,
            description=api_key.description,
            enabled=api_key.enabled,
            id=api_key.id,
            lastUpdatedDate=api_key.lastUpdatedDate,
            name=api_key.name,
            stageKeys=self._format_stage_keys_for_response(api_key.stageKeys),
            tags=api_key.tags or {},
            value=api_key.value,
        )

    def _get_api_key_or_404(self, api_key_id: str) -> AwsApiKeys:
        stmt = select(AwsApiKeys).where(AwsApiKeys.id == api_key_id)
        result = self.db.execute(stmt)
        api_key = result.scalar_one_or_none()
        if not api_key:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="ApiKey not found",
            )
        return api_key

    # ---------- Public methods ----------

    def create_api_key(self, data: ApiKeyCreateRequest) -> CreateApiKeyResponse:
        api_key = AwsApiKeys(
            id=data.value or data.name,  # спрощено: id = value або name
            customerId=data.customerId,
            description=data.description,
            enabled=data.enabled,
            generateDistinctId=data.generateDistinctId,
            name=data.name,
            stageKeys=self._format_stage_keys_for_storage(
                [sk.model_dump() for sk in data.stageKeys]
            ),
            tags=data.tags or {},
            value=data.value,
        )
        self.db.add(api_key)
        self.db.commit()
        self.db.refresh(api_key)
        return CreateApiKeyResponse(**self._to_response_model(api_key).model_dump())

    def get_api_key(self, api_key_id: str, include_value: bool) -> GetApiKeyResponse:
        api_key = self._get_api_key_or_404(api_key_id)
        body = self._to_response_model(api_key)
        if not include_value:
            body.value = None
        return GetApiKeyResponse(**body.model_dump())

    def delete_api_key(self, api_key_id: str) -> None:
        api_key = self._get_api_key_or_404(api_key_id)
        self.db.delete(api_key)
        self.db.commit()

    def update_api_key(
        self, api_key_id: str, data: ApiKeyUpdateRequest
    ) -> UpdateApiKeyResponse:
        api_key = self._get_api_key_or_404(api_key_id)

        for op in data.patchOperations:
            path = op.path.lstrip("/")
            value = op.value
            if op.op.lower() not in {"replace", "add"}:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Unsupported patch operation: {op.op}",
                )

            if path in {"name", "description", "customerId", "value"}:
                setattr(api_key, path, value)
            elif path == "enabled":
                api_key.enabled = value.lower() in {"true", "1", "yes"}
            elif path == "tags":
                api_key.tags = api_key.tags or {}
                # очікуємо, що value – це ключ=значення або JSON, але для простоти:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Direct tags replacement not supported in this demo",
                )
            elif path == "stageKeys":
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="stageKeys patch not supported in this demo",
                )
            else:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Unsupported path: {path}",
                )

        self.db.commit()
        self.db.refresh(api_key)
        return UpdateApiKeyResponse(
            **self._to_response_model(api_key).model_dump()
        )
