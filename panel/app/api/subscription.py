from fastapi import APIRouter, HTTPException
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models.vpn_user import VpnUser
from app.services.link_generator import vless_link_for_user, build_subscription_content

router = APIRouter(prefix="/sub", tags=["subscription"])


@router.get("/{uuid}", response_class=PlainTextResponse)
def get_subscription(uuid: str):
    """
    این آدرس عمومی و بدون نیاز به لاگین است (خودِ uuid کاربر به‌عنوان توکن
    عمل می‌کند) — دقیقا همان آدرسی که در ربات تلگرام و کلاینت‌های VPN
    (مثل v2rayNG با فرمت subscription) استفاده می‌شود.
    """
    db: Session = SessionLocal()
    try:
        user = db.query(VpnUser).filter(VpnUser.uuid == uuid).first()
        if not user or user.status != "active":
            raise HTTPException(status_code=404, detail="not found")
        link = vless_link_for_user(user.username, user.uuid)
        return build_subscription_content([link])
    finally:
        db.close()
