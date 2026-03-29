from sqlalchemy import Column, Integer, String, DateTime, func
from app.core.database import Base


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(String(64), unique=True, index=True)
    name = Column(String(255), nullable=True)
    host = Column(String(255), nullable=True)
    severity = Column(Integer, default=0)
    time = Column(DateTime, nullable=True)
    status = Column(Integer, default=0)
    created_at = Column(DateTime, server_default=func.now())
