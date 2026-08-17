import uuid as uuid_lib
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.deps import get_current_admin
from app.models.vpn_user import VpnUser
from app.models.admin import Admin
from app.schemas.vpn_user import VpnUserCreate, VpnUserOut
from app.services.link_generator import subscription_url_for, vless_link_for_user
from app.services import xray_manager

router = APIRouter(prefix="/api/users", tags=["vpn-users"])


def _resync_xray(db: Session):
    """همه‌ی کاربرهای active رو از دیتابیس می‌خونه و Xray رو با اونا ری‌استارت می‌کنه."""
    active_users = (
        db.query(VpnUser).filter(VpnUser.status == "active").all()
    )
    payload = [{"uuid": u.uuid, "email": u.username} for u in active_users]
    ok, message = xray_manager.sync_and_restart(payload)
    if not ok:
        raise HTTPException(status_code=500, detail=f"Xray sync failed: {message}")


@router.post("/", response_model=VpnUserOut)
def create_user(payload: VpnUserCreate, db: Session = Depends(get_db), admin: Admin = Depends(get_current_admin)):
    if db.query(VpnUser).filter(VpnUser.username == payload.username).first():
        raise HTTPException(status_code=400, detail="این نام کاربری قبلا ثبت شده")

    new_user = VpnUser(
        username=payload.username,
        uuid=str(uuid_lib.uuid4()),
        data_limit_bytes=int(payload.data_limit_gb * 1024 ** 3),
        expire_at=datetime.utcnow() + timedelta(days=payload.expire_days) if payload.expire_days else None,
        telegram_id=payload.telegram_id,
        note=payload.note,
        created_by_admin_id=admin.id,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    _resync_xray(db)

    out = VpnUserOut.model_validate(new_user)
    out.subscription_url = subscription_url_for(new_user.uuid)
    out.config_link = vless_link_for_user(new_user.username, new_user.uuid)
    return out


@router.get("/", response_model=list[VpnUserOut])
def list_users(db: Session = Depends(get_db), admin: Admin = Depends(get_current_admin)):
    users = db.query(VpnUser).all()
    result = []
    for u in users:
        out = VpnUserOut.model_validate(u)
        out.subscription_url = subscription_url_for(u.uuid)
        out.config_link = vless_link_for_user(u.username, u.uuid)
        result.append(out)
    return result


@router.delete("/{username}")
def delete_user(username: str, db: Session = Depends(get_db), admin: Admin = Depends(get_current_admin)):
    user = db.query(VpnUser).filter(VpnUser.username == username).first()
    if not user:
        raise HTTPException(status_code=404, detail="کاربر پیدا نشد")
    db.delete(user)
    db.commit()
    _resync_xray(db)
    return {"detail": "کاربر حذف شد"}


@router.post("/{username}/renew", response_model=VpnUserOut)
def renew_user(username: str, extra_days: int, extra_gb: float = 0, db: Session = Depends(get_db), admin: Admin = Depends(get_current_admin)):
    user = db.query(VpnUser).filter(VpnUser.username == username).first()
    if not user:
        raise HTTPException(status_code=404, detail="کاربر پیدا نشد")

    base_time = user.expire_at if user.expire_at and user.expire_at > datetime.utcnow() else datetime.utcnow()
    user.expire_at = base_time + timedelta(days=extra_days)
    user.data_limit_bytes += int(extra_gb * 1024 ** 3)
    user.status = "active"
    db.commit()
    db.refresh(user)

    _resync_xray(db)

    out = VpnUserOut.model_validate(user)
    out.subscription_url = subscription_url_for(user.uuid)
    out.config_link = vless_link_for_user(user.username, user.uuid)
    return out
