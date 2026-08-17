"""
تنظیمات مرکزی پروژه Matix
همه‌ی مقادیر حساس از Environment Variables خونده میشن (مناسب دیپلوی روی Railway)
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # ---- عمومی ----
    APP_NAME: str = "Matix Panel"
    DEBUG: bool = False

    # ---- امنیت ----
    SECRET_KEY: str = "CHANGE_ME_IN_RAILWAY_VARIABLES"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # ۲۴ ساعت

    # ---- دیتابیس (روی Railway از پلاگین Postgres، این متغیر خودکار ساخته میشه) ----
    DATABASE_URL: str = "sqlite:///./matix.db"

    # ---- اتصال به Xray-core (روی همون سرور یا سروری که نود روشه) ----
    XRAY_API_HOST: str = "127.0.0.1"
    XRAY_API_PORT: int = 62789
    XRAY_SUBSCRIPTION_URL_PREFIX: str = "https://your-domain.up.railway.app/sub"

    # ---- مدیریت واقعی Xray-core (فایل کانفیگ + پروسه) ----
    # این پنل خودش Xray-core رو به عنوان یک زیرپروسه اجرا و مدیریت می‌کنه.
    XRAY_BIN_PATH: str = "/app/bin/xray"
    XRAY_CONFIG_PATH: str = "/app/xray_config.json"
    # آدرس عمومی که کلاینت‌ها برای اتصال استفاده می‌کنن (دامنه/آی‌پی سرور Xray،
    # نه لزوما همون دامنه‌ی HTTP خودِ پنل روی Railway - چون این یک پورت TCP خامه
    # و باید از طریق Railway TCP Proxy یا یک VPS جدا expose بشه)
    XRAY_PUBLIC_HOST: str = "your-server-address"
    XRAY_INBOUND_PORT: int = 443
    XRAY_WS_PATH: str = "/xray-ws"

    # ---- ادمین پیش‌فرض (فقط بار اول ساخته میشه) ----
    ADMIN_USERNAME: str = "admin"
    ADMIN_PASSWORD: str = "CHANGE_ME"

    # ---- ربات تلگرام (برای اینکه بک‌اند بتونه به کاربرا نوتیف بده) ----
    TELEGRAM_BOT_TOKEN: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
