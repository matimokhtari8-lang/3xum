from sqlalchemy import Column, Integer, String, Boolean, DateTime, func
from app.db.session import Base


class Admin(Base):
    __tablename__ = "admins"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(64), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_sudo = Column(Boolean, default=False)   # ادمین اصلی یا زیرمجموعه (فروشنده)
    telegram_id = Column(String(64), nullable=True)  # برای اتصال به ربات
    created_at = Column(DateTime(timezone=True), server_default=func.now())
