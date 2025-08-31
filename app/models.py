from sqlalchemy import Column, Integer, String, ARRAY, DateTime, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
from .database import Base

class CommandExecution(Base):
    __tablename__ = "command_executions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    execution_id = Column(UUID(as_uuid=True), default=uuid.uuid4, unique=True, nullable=False)
    user_id = Column(Integer, nullable=False)
    commands = Column(ARRAY(String), nullable=False)
    result = Column(ARRAY(String), nullable=True)
    status = Column(Enum("Pending", "Success", "Fail", name="status_enum"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
