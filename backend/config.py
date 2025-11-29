import os
from dotenv import load_dotenv

load_dotenv()


class BaseConfig:
    SQL_ALCHEMY_TRACK_MODIFICATIONS = False


class LocalDevelopmentConfig(BaseConfig):
    SQLALCHEMY_DATABASE_URI = "sqlite:///database.sqlite3"
    DEBUG = True
    SECRET_KEY = os.environ.get("SECRET_KEY")
    SECURITY_PASSWORD_SALT = os.environ.get("SECURITY_PASSWORD_SALT")
    SECURITY_PASSWORD_HASH = "argon2"
    WTF_CSRF_ENABLED = False

    # Flask-Security Token Authentication
    SECURITY_TOKEN_AUTHENTICATION_HEADER = "Authentication-Token"
    SECURITY_TOKEN_MAX_AGE = 2592000  # 30 days in seconds
    SECURITY_REGISTERABLE = False  # Disable registration endpoints
    SECURITY_SEND_REGISTER_EMAIL = False
    SECURITY_CHANGEABLE = False  # Disable password change endpoints
    SECURITY_RECOVERABLE = False  # Disable password recovery endpoints

    # Flask-Caching
    CACHE_TYPE = "RedisCache"
    CACHE_REDIS_URL = "redis://localhost:6379/0"
    CACHE_DEFAULT_TIMEOUT = 300

    # Celery
    CELERY = dict(
        broker_url="redis://localhost:6379/0",
        result_backend="redis://localhost:6379/1",
        task_ignore_result=True,
    )


class ProductionConfig(BaseConfig):
    DEBUG = False
