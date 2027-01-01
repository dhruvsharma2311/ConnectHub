
from pydantic_settings import BaseSettings, SettingsConfigDict

# BaseSettings -- reads configuration from environment variables.
class Settings(BaseSettings):

    DB_HOST: str
    DB_PORT: int = 3306
    DB_USER: str
    DB_PASSWORD: str
    DB_NAME: str
    
    # Add JWT configuration
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Add Cloudinary configuration
    CLOUDINARY_CLOUD_NAME: str
    CLOUDINARY_API_KEY: str
    CLOUDINARY_API_SECRET: str
    
    # Redis 
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # SettingsConfigDict tells Pydantic where to load environment variables from.
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

# settings = Settings() creates one configuration object for the application
settings = Settings()
