from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class AlertBase(BaseModel):
    event_id: str
    name: Optional[str] = None
    host: Optional[str] = None
    severity: int = 0
    time: Optional[datetime] = None
    status: int = 0


class AlertResponse(AlertBase):
    id: int
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class AlertWithSolutions(BaseModel):
    alert: AlertResponse
    solutions: list
