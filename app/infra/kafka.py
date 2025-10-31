from aiokafka import AIOKafkaProducer
from aiokafka.admin import AIOKafkaAdminClient, NewTopic

from app.settings import settings

kafka_producer: AIOKafkaProducer = None


async def init_kafka_producer():
    global kafka_producer
    kafka_producer = AIOKafkaProducer(
        bootstrap_servers=settings.kafka_bootstrap_servers,
        acks="all",  # wait for all replicas to ack, as a workaround min-insync-replicas can be used to reduce latency
    )
    await kafka_producer.start()


def get_kafka_producer() -> AIOKafkaProducer:
    return kafka_producer


async def init_kafka_topics():
    admin_client = AIOKafkaAdminClient(
        bootstrap_servers=settings.kafka_bootstrap_servers
    )
    await admin_client.start()

    try:
        topic_list = [
            NewTopic(
                name=settings.kafka_application_requests_topic_name,
                num_partitions=settings.kafka_application_requests_partitions,
                replication_factor=1,
            )
        ]
        await admin_client.create_topics(new_topics=topic_list, validate_only=False)
    except Exception:
        # Topic might already exist, which is fine
        pass
    finally:
        await admin_client.close()
