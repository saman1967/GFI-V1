from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "GFI API"
    environment: str = "development"
    secret_key: str = "development-only-change-me"
    database_url: str = "postgresql+psycopg://gfi:gfi_dev_password@localhost:5432/gfi"
    cors_origins: str = "http://localhost:3000,http://localhost:8080"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
