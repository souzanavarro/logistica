from pydantic import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "Fleet Platform"
    API_VERSION: str = "v1"
    POSTGRES_HOST: str = "postgres"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "fleet"
    POSTGRES_USER: str = "fleet"
    POSTGRES_PASSWORD: str = "fleet"
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    MQTT_HOST: str = "mosquitto"
    MQTT_PORT: int = 1883
    SECRET_KEY: str = "change-me"
    OIDC_ISSUER: str | None = None
    S3_ENDPOINT: str | None = 'http://minio:9000'
    S3_REGION: str = 'us-east-1'
    S3_BUCKET: str = 'fleet-attachments'
    S3_ACCESS_KEY: str = 'minioadmin'
    S3_SECRET_KEY: str = 'minioadmin'
    OSRM_URL: str = 'http://osrm:5000'

    class Config:
        env_file = ".env"

settings = Settings()
