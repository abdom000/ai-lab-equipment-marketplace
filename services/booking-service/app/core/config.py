from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="")

    service_name: str = "booking-service"
    booking_database_url: str
    kafka_bootstrap_servers: str = "kafka:9092"
    kafka_booking_events_topic: str = "booking-events"


settings = Settings()
