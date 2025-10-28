from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str
    POSTGRES_SERVER: str
    POSTGRES_PORT: int
    POSTGRES_DB: str
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    DATABASE_URL: str

    SECRET_KEY: str
    ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int

    DOMAIN: str
    ENVIRONMENT: str
    BACKEND_CORS_ORIGINS: str
    FIRST_SUPERUSER: str
    FIRST_SUPERUSER_PASSWORD: str
    API_V1_STR: str

    class Config:
        env_file = ".env"  # <- THIS MAKES Pydantic READ YOUR .env
        env_file_encoding = "utf-8"


settings = Settings()
