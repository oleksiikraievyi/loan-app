from typing import AsyncGenerator
from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.infra.db import init_db
from app.infra.kafka import get_kafka_producer, init_kafka_producer, init_kafka_topics
from app.infra.redis import get_redis, init_redis
from app.routes import applications
from app.workers.change_application_status_worker import (
    ChangeApplicationRequestStatusWorker,
)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    await init_db()
    await init_kafka_topics()
    await init_kafka_producer()
    init_redis()

    worker_task = ChangeApplicationRequestStatusWorker.start_worker()

    yield

    # haven't figured out how to deal with Unclosed AIOKafkaConsumer error
    # probably need to dig deeper into how to more gracefuly shutdown an app
    # maybe some delay in lifespan will fix it
    await ChangeApplicationRequestStatusWorker.stop_worker(worker_task)
    await get_kafka_producer().stop()
    await get_redis().aclose()


app = FastAPI(title="Loan Application API", lifespan=lifespan)
app.include_router(applications.router)
