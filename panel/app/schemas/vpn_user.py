from datetime import datetime
from pydantic import BaseModel, ConfigDict


class VpnUserCreate(BaseModel):
    username: str
    data_limit_gb: float = 0        # ۰ = نامحدود
    expire_days: int = 30           # مدت اعتبار به روز
    telegram_id: str | None = None
    note: str | None = None


class VpnUserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    uuid: str
    status: str
    used_traffic_bytes: int
    data_limit_bytes: int
    expire_at: datetime | None
    subscription_url: str | None = None
    config_link: str | None = None
