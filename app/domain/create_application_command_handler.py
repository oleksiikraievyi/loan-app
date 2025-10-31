from __future__ import annotations

import uuid
from dataclasses import dataclass

from aiokafka import AIOKafkaProducer
from fastapi import Depends

from app.domain.models import ApplicationRequest
from app.infra.kafka import get_kafka_producer
from app.settings import settings


@dataclass
class CreateApplicationCommand:
    applicant_id: str
    amount: int
    term_months: int


class CreateApplicationCommandHandler:
    def __init__(self, kafka_producer: AIOKafkaProducer) -> None:
        self.kafka_producer = kafka_producer

    async def handle(self, command: CreateApplicationCommand) -> None:
        application_request = ApplicationRequest(
            application_id=f"{command.applicant_id}-{uuid.uuid4()}",
            applicant_id=command.applicant_id,
            amount=command.amount,
            term_months=command.term_months,
        )

        await self.kafka_producer.send_and_wait(
            settings.kafka_application_requests_topic_name,
            key=command.applicant_id.encode(),
            value=application_request.to_kafka_message(),
        )

    @staticmethod
    def get_handler(
        kafka_producer: AIOKafkaProducer = Depends(get_kafka_producer),
    ) -> CreateApplicationCommandHandler:
        return CreateApplicationCommandHandler(kafka_producer)
