from sqlalchemy import Column, Integer, Text, TIMESTAMP, func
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
