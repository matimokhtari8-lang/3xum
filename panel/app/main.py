from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.db.session import Base, engine, SessionLocal
from app.models.admin import Admin
from app.core.security import hash_password
from app.api import auth, vpn_users, subscription
from app.services import xray_manager
from app.models.vpn_user import VpnUser

app = FastAPI(title=settings.APP_NAME)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(vpn_users.router)
app.include_router(subscription.router)


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)

    # ساخت ادمین پیش‌فرض در اولین اجرا (فقط اگه هیچ ادمینی وجود نداشته باشه)
    db = SessionLocal()
    try:
        if not db.query(Admin).first():
            admin = Admin(
                username=settings.ADMIN_USERNAME,
                hashed_password=hash_password(settings.ADMIN_PASSWORD),
                is_sudo=True,
            )
            db.add(admin)
            db.commit()
    finally:
        db.close()

    # Xray-core رو با کاربرهای فعلی فعال بالا میاره (اگه از قبل هیچ‌کدوم نبودن، خالی اجرا میشه)
    db = SessionLocal()
    try:
        active_users = db.query(VpnUser).filter(VpnUser.status == "active").all()
        payload = [{"uuid": u.uuid, "email": u.username} for u in active_users]
        xray_manager.sync_and_restart(payload)
    finally:
        db.close()


@app.on_event("shutdown")
def on_shutdown():
    xray_manager.stop()


@app.get("/")
def health_check():
    return {"status": "ok", "app": settings.APP_NAME}
