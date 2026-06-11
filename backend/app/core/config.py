from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置，优先从 .env 文件读取"""
    DATABASE_URL: str = "mysql+pymysql://root:password@localhost:3306/lab_instrument"
    SECRET_KEY: str = "change-this-to-a-very-long-random-secret-key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480

    class Config:
        env_file = ".env"


settings = Settings()
