from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, func
from app.core.database import Base


class DeviceManagement(Base):
    __tablename__ = "device_management"

    id = Column(Integer, primary_key=True, index=True)
    ip = Column(String(15), nullable=True)
    community = Column(String(50), nullable=True)
    zabbix_hostid = Column(String(64), nullable=True)
    status = Column(String(20), nullable=True)
    message = Column(Text, nullable=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
