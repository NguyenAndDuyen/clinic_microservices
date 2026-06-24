from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str = "cliniccare-demo-secret-change-me"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    SERVICE_NAME: str = "auth-service"


settings = Settings()
