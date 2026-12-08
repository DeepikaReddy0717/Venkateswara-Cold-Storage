import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True, "pool_recycle": 280}
    if os.getenv("MYSQL_SSL_CA"):
        SQLALCHEMY_ENGINE_OPTIONS["connect_args"] = {"ssl": {"ca": os.getenv("MYSQL_SSL_CA")}}
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.getenv("APP_ENV") == "production"
    PERMANENT_SESSION_LIFETIME = 3600
