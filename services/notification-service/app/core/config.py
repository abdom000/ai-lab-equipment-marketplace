from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="")

    service_name: str = "notification-service"
    notification_database_url: str


settings = Settings()
