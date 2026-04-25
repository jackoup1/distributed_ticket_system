from sqlalchemy import Column, Integer, Text, TIMESTAMP, func, String
from app.db import Base


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(String(64), nullable=False, index=True)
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
    timestamp = Column(TIMESTAMP, server_default=func.current_timestamp(), index=True)
    service_name = Column(String(50), nullable=False)
    request_id = Column(String(64), nullable=False, index=True)
    action = Column(String(80), nullable=False)
    status = Column(String(20), nullable=False)
    source = Column(String(80), nullable=False)
    payload = Column(Text, nullable=True)


class RequestState(Base):
    __tablename__ = "request_states"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(TIMESTAMP, server_default=func.current_timestamp(), index=True)
    request_id = Column(String(64), nullable=False, index=True)
    state = Column(String(30), nullable=False, index=True)
    service_name = Column(String(50), nullable=False)
    status = Column(String(20), nullable=False)
    source = Column(String(80), nullable=False)
    details = Column(Text, nullable=True)
