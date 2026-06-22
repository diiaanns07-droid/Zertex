from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    anthropic_api_key: str
    model: str = "claude-haiku-4-5-20251001"
    app_name: str = "PromBilimDala"

    class Config:
        env_file = ".env"


settings = Settings()
