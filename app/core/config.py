from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Karting Race Control"
    jwt_secret: str = "change-me"
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 15
    refresh_token_days: int = 14
    database_url: str = "sqlite:///./karting.db"


settings = Settings()
