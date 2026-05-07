# app/core/config.py
# This file reads all variables from your .env file
# and makes them available throughout your entire application
# Instead of reading .env in every file, you just import 'settings'

from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Application settings
    APP_NAME: str = "FinFlow"       # Default value if not found in .env
    APP_ENV: str = "development"
    DEBUG: bool = True

    # Database — no default, MUST be in .env or app crashes at startup
    # This is intentional — you never want to run without a database
    DATABASE_URL: str

    # Security
    SECRET_KEY: str                 # Used to sign and verify JWT tokens
    ACCESS_TOKEN_EXPIRE: int = 30   # Token expires after 30 minutes

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    class Config:
        env_file = ".env"           # Tell Pydantic where to find variables
        case_sensitive = True       # DATABASE_URL != database_url

# Create ONE instance of Settings
# All other files will import this single instance
# This way .env is only read once when app starts
settings = Settings()