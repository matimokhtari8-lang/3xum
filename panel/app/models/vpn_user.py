import enum
from sqlalchemy import (
    Column, Integer, String, DateTime, BigInteger, Enum, ForeignKey, JSON, func
)
from sqlalchemy.orm import relationship
from app.db.session import Base


class UserStatus(str, enum.Enum):
    active = "active"
    disabled = "disabled"
    limited = "limited"     # به سقف حجم رسیده
    expired = "expired"


class ProtocolType(str, enum.Enum):
    vmess = "vmess"
    vless = "vless"
    trojan = "trojan"
    shadowsocks = "shadowsocks"


class VpnUser(Base):
    """هر رکورد یک مشتری‌ست که یک یا چند کانفیگ (اینباند) بهش تعلق می‌گیره"""
    __tablename__ = "vpn_users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(64), unique=True, index=True, nullable=False)
    uuid = Column(String(64), unique=True, index=True, nullable=False)   # شناسه یکتا در Xray
    status = Column(Enum(UserStatus), default=UserStatus.active)

    data_limit_bytes = Column(BigInteger, default=0)      # ۰ یعنی نامحدود
    used_traffic_bytes = Column(BigInteger, default=0)

    expire_at = Column(DateTime(timezone=True), nullable=True)
    note = Column(String(255), nullable=True)

    # ارتباط با کاربر تلگرامی که این اکانت رو خریده (برای ربات فروش)
    telegram_id = Column(String(64), nullable=True, index=True)

    created_by_admin_id = Column(Integer, ForeignKey("admins.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    inbounds = relationship("UserInbound", back_populates="user", cascade="all, delete-orphan")


class Node(Base):
    """سرورهای خروجی (نودها) - پنل می‌تونه چند نود رو مدیریت کنه"""
    __tablename__ = "nodes"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(64), nullable=False)
    address = Column(String(255), nullable=False)
    api_port = Column(Integer, default=62789)
    is_active = Column(Integer, default=1)
    extra = Column(JSON, nullable=True)  # تنظیمات اضافه هر نود


class UserInbound(Base):
    """کانفیگ اختصاصی هر کاربر روی هر پروتکل/نود"""
    __tablename__ = "user_inbounds"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("vpn_users.id"))
    node_id = Column(Integer, ForeignKey("nodes.id"))
    protocol = Column(Enum(ProtocolType), nullable=False)
    settings = Column(JSON, nullable=True)  # پورت، نتورک، تنظیمات ریلیتی/تی‌ال‌اس و ...

    user = relationship("VpnUser", back_populates="inbounds")
