from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "Wallet service"
    VERSION: str = "1.0.0"
    API_PREFIX: str = "/api/v1"

    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_DB: str = "wallet_db"
    POSTGRES_HOST: str = "prod_db"
    POSTGRES_PORT: str = "5432"

    DATABASE_URl: Optional[str] = None

    @property
    def databaseUrl(self):
        if self.DATABASE_URl:
            return self.DATABASE_URl
        return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

settings = Settings()