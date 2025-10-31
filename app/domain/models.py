from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel
from sqlmodel import Field, SQLModel

# Ideally we should have separate domain models
# but since it's 1-1 with db and kafka models
# we can use the same model for all layers


# Kafka models
class ApplicationRequest(BaseModel):
    application_id: str
    applicant_id: str
    amount: int
    term_months: int

    def to_kafka_message(self) -> bytes:
        return self.model_dump_json().encode()

    @staticmethod
    def from_kafka_message(message: bytes) -> ApplicationRequest:
        return ApplicationRequest.model_validate_json(message.decode())


# DB models
class ApplicationStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class Application(SQLModel, table=True):
    id: str | None = Field(primary_key=True)
    applicant_id: str = Field(nullable=False)
    amount: int = Field(gt=0)
    term_months: int = Field(ge=1, le=12)
    status: ApplicationStatus = Field(default=ApplicationStatus.PENDING)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
