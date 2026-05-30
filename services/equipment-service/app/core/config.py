from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="")

    service_name: str = "equipment-service"
    equipment_database_url: str


settings = Settings()
