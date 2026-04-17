from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg2://cp_user:cp_password@db:5432/cp_db"
    admin_token: str = "admin-token"
    specialist_token: str = "specialist-token"
    user_token: str = "user-token"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
