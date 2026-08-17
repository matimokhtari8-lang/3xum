from pydantic_settings import BaseSettings, SettingsConfigDict


class BotSettings(BaseSettings):
    BOT_TOKEN: str
    PANEL_BASE_URL: str = "https://your-panel.up.railway.app"
    PANEL_ADMIN_USERNAME: str = "admin"
    PANEL_ADMIN_PASSWORD: str = ""

    ADMIN_TELEGRAM_IDS: str = ""   # آیدی عددی ادمین‌ها، با کاما جدا شده

    # ---- اطلاعات کارت برای پرداخت کارت‌به‌کارت ----
    CARD_NUMBER: str = "0000-0000-0000-0000"
    CARD_HOLDER_NAME: str = "نام صاحب کارت"

    # درگاه پرداخت (فاز بعد کامل میشه - مثلا زرین‌پال یا رمزارز)
    ZARINPAL_MERCHANT_ID: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def admin_ids(self) -> list[int]:
        return [int(x) for x in self.ADMIN_TELEGRAM_IDS.split(",") if x.strip()]


settings = BotSettings()
