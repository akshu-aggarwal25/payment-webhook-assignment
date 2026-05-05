from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "postgresql://webhook:webhook@localhost:5432/webhook_db"
    webhook_shared_secret: str = "test_secret"
    signature_header_razorpay: str = "X-Razorpay-Signature"
    signature_header_paypal: str = "X-PayPal-Signature"


@lru_cache
def get_settings() -> Settings:
    return Settings()
