import os

from sqlalchemy.engine import URL


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY")
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024
    SMTP_HOST = os.environ.get("SMTP_HOST")
    SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
    SMTP_USERNAME = os.environ.get("SMTP_USERNAME")
    SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD")
    SMTP_FROM = os.environ.get("SMTP_FROM")
    SMTP_USE_TLS = os.environ.get("SMTP_USE_TLS", "true").lower() == "true"
    PUBLIC_BASE_URL = os.environ.get("PUBLIC_BASE_URL")
    PAYSTACK_API_SECRET_KEY = os.environ.get("PAYSTACK_API_SECRET_KEY")
    WASH2GO_COMMISSION_PERCENT = os.environ.get(
        "WASH2GO_COMMISSION_PERCENT", "15"
    )
    WASH2GO_CALLOUT_PERCENT = os.environ.get(
        "WASH2GO_CALLOUT_PERCENT", "15"
    )
    WASH2GO_CALLOUT_CAP_NGN = os.environ.get(
        "WASH2GO_CALLOUT_CAP_NGN", "1000"
    )
    WASH2GO_PAYOUT_RETRY_MINUTES = int(
        os.environ.get("WASH2GO_PAYOUT_RETRY_MINUTES", "15")
    )
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE", "false").lower() == "true"
    SQLALCHEMY_DATABASE_URI = URL.create(
        drivername="mysql+mysqlconnector",
        username=os.environ.get("DB_USER", "root"),
        password=os.environ.get("DB_PASSWORD", ""),
        host=os.environ.get("DB_HOST", "127.0.0.1"),
        port=int(os.environ.get("DB_PORT", "3306")),
        database=os.environ.get("DB_NAME", "wash2go_latest"),
    )
    SQLALCHEMY_ENGINE_OPTIONS = {"connect_args": {"use_pure": True}}
    SQLALCHEMY_TRACK_MODIFICATIONS = False
