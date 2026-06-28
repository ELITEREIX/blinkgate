from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_url: str = "sqlite:///quant_db.sqlite"
    redis_url: str | None = None
    rabbitmq_url: str | None = None
    anthropic_api_key: str | None = None

    class Config:
        env_file = ".env"

settings = Settings()
