from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class DeviceBase(BaseModel):
    ip: str
    community: str = "public"


class DeviceCreate(DeviceBase):
    pass


class DeviceResponse(DeviceBase):
    id: int
    zabbix_hostid: Optional[str] = None
    status: Optional[str] = None
    message: Optional[str] = None
    created_by: Optional[int] = None
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class DeviceAddResponse(BaseModel):
    success: bool
    message: str
    zabbix_hostid: Optional[str] = None
