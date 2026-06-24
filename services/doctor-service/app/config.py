from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str
    SERVICE_NAME: str = "doctor-service"


settings = Settings()
