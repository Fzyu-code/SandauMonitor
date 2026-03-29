from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class KnowledgeBaseBase(BaseModel):
    title: str
    keywords: Optional[str] = None
    solution: Optional[str] = None


class KnowledgeBaseCreate(KnowledgeBaseBase):
    pass


class KnowledgeBaseUpdate(BaseModel):
    title: Optional[str] = None
    keywords: Optional[str] = None
    solution: Optional[str] = None


class KnowledgeBaseResponse(KnowledgeBaseBase):
    id: int
    created_by: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
