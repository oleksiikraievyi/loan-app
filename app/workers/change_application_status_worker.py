import asyncio
from aiokafka import AIOKafkaConsumer, ConsumerRecord

from app.domain.save_application_command_handler import (
    SaveApplicationCommand,
    SaveApplicationCommandHandler,
)
from app.domain.models import ApplicationRequest
from app.infra.db import get_session
from app.repositories.application_cache import get_application_cache
from app.repositories.application_repository import get_application_repository
from app.settings import settings


class ChangeApplicationRequestStatusWorker:
    @staticmethod
    def start_worker() -> asyncio.Task:
        return asyncio.create_task(ChangeApplicationRequestStatusWorker().run())

    @staticmethod
    async def stop_worker(worker_task: asyncio.Task) -> None:
        worker_task.cancel()
        try:
            # shutting down gracefully
            await worker_task
        except asyncio.CancelledError:
            pass

    async def run(self) -> None:
        consumer = self._get_kafka_consumer()
        await consumer.start()

        try:
            async for msg in consumer:
                await self._process_message(consumer, msg)
        finally:
            await consumer.stop()

    def _get_kafka_consumer(self) -> AIOKafkaConsumer:
        loop = asyncio.get_event_loop()

        return AIOKafkaConsumer(
            settings.kafka_application_requests_topic_name,
            loop=loop,
            bootstrap_servers=settings.kafka_bootstrap_servers,
            group_id=settings.kafka_application_requests_consumer_group,
            auto_offset_reset="earliest",
            value_deserializer=ApplicationRequest.from_kafka_message,
        )

    async def _process_message(
        self, consumer: AIOKafkaConsumer, msg: ConsumerRecord
    ) -> None:
        deserialized_msg: ApplicationRequest = msg.value
        command = SaveApplicationCommand(
            application_id=deserialized_msg.application_id,
            applicant_id=deserialized_msg.applicant_id,
            amount=deserialized_msg.amount,
            term_months=deserialized_msg.term_months,
        )

        async with get_session() as session:  # type: ignore[attr-defined]
            handler = SaveApplicationCommandHandler.get_handler(
                get_application_repository(session),
                get_application_cache(),
            )

            try:
                await handler.handle(command)
                await consumer.commit(msg.offset)
            except Exception:
                # discuss strategy for failed messages
                # doing commit for now to avoid infinite loop
                await consumer.commit(msg.offset)
