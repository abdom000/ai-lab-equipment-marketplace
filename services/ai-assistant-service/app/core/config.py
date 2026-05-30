from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    service_name: str = "ai-assistant-service"
    ollama_base_url: str = "http://host.docker.internal:11434"
    ollama_model: str = "mistral:latest"
    ollama_timeout_seconds: int = 90


settings = Settings()
