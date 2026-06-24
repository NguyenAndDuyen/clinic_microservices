from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str
    DOCTOR_SERVICE_URL: str = "http://doctor-service:8000"
    SERVICE_NAME: str = "appointment-service"


settings = Settings()
