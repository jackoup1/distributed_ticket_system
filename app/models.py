from sqlalchemy import Column, Integer, Text, TIMESTAMP, func, String
from app.db import Base


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)
    requester_name = Column(Text, nullable=False)
    requester_email = Column(Text, nullable=False)
    title = Column(Text, nullable=False)
    description = Column(Text, nullable=False)
    category = Column(Text)
    priority = Column(Text)
    assigned_team = Column(Text)
    status = Column(Text, nullable=False, default="queued")
    error_message = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())
    updated_at = Column(
        TIMESTAMP,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
    )


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(String(50), index=True)
    service = Column(String(50))                # "API" or "Worker"
    action = Column(String(50))                 # "RECEIVED", "AUTHENTICATED", "QUEUED", etc.
    status = Column(String(50))                 # "SUCCESS" or "FAILURE"
    payload = Column(Text, nullable=True)       # Optional: Store extra info
    timestamp = Column(TIMESTAMP, server_default=func.current_timestamp())