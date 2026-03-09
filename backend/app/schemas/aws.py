from typing import List, Dict, Optional
from pydantic import BaseModel, Field

# ---------- Request Schemas ----------
class StageKey(BaseModel):
    restApiId: str
    stageName: str

class ApiKeyCreateRequest(BaseModel):
    customerId: str
    description: Optional[str] = None
    enabled: bool = True
    generateDistinctId: bool = False
    name: str
    stageKeys: List[StageKey] = []
    tags: Dict[str, str] = {}
    value: Optional[str] = None

class PatchOperation(BaseModel):
    from_: Optional[str] = Field(None, alias="from")
    op: str
    path: str
    value: str

class ApiKeyUpdateRequest(BaseModel):
    patchOperations: List[PatchOperation]

# ---------- Response Schemas ----------
class ApiKeyBodyResponse(BaseModel):
    createdDate: int
    customerId: str
    description: Optional[str] = None
    enabled: bool
    id: str = Field(..., alias="id")
    lastUpdatedDate: int
    name: str
    stageKeys: List[str] = []
    tags: Dict[str, str] = {}  
    value: Optional[str] = None

    class Config:
        from_attributes = True
        populate_by_name = True

class CreateApiKeyResponse(ApiKeyBodyResponse):
    pass

class GetApiKeyResponse(ApiKeyBodyResponse):
    pass

class UpdateApiKeyResponse(ApiKeyBodyResponse):
    pass