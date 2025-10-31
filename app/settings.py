from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    postgres_connection_string: str

    kafka_bootstrap_servers: str
    kafka_application_requests_topic_name: str = Field("application-requests")
    kafka_application_requests_consumer_group: str = Field(
        "application-requests-consumer-group"
    )
    kafka_application_requests_partitions: int = Field(3)

    redis_host: str
    redis_port: int
    redis_db: int

    application_amount_threshold: int = Field(10000)
    application_cache_ttl_seconds: int = Field(60 * 60)


settings = Settings()
