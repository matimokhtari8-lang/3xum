"""
نگه‌داری سفارش‌های در انتظار تایید ادمین (پرداخت کارت‌به‌کارت).

⚠️ این یک دیکشنری در حافظه‌ست - ساده و کافی برای شروع، اما با ری‌استارت
ربات پاک می‌شه. برای مقیاس واقعی/پروداکشن بهتره جایگزین با یک جدول در
دیتابیس (یا حتی خودِ پنل Matix) بشه.
"""
import uuid
from dataclasses import dataclass, field


@dataclass
class PendingOrder:
    order_id: str
    telegram_id: int
    telegram_username: str | None
    plan_id: str
    receipt_file_id: str | None = None
    status: str = "awaiting_receipt"  # awaiting_receipt -> pending_review -> approved/rejected


_orders: dict[str, PendingOrder] = {}


def create_order(telegram_id: int, telegram_username: str | None, plan_id: str) -> PendingOrder:
    order_id = uuid.uuid4().hex[:10]
    order = PendingOrder(order_id=order_id, telegram_id=telegram_id,
                          telegram_username=telegram_username, plan_id=plan_id)
    _orders[order_id] = order
    return order


def get_order(order_id: str) -> PendingOrder | None:
    return _orders.get(order_id)


def set_receipt(order_id: str, file_id: str):
    order = _orders.get(order_id)
    if order:
        order.receipt_file_id = file_id
        order.status = "pending_review"


def set_status(order_id: str, status: str):
    order = _orders.get(order_id)
    if order:
        order.status = status


def find_awaiting_order_for_user(telegram_id: int) -> PendingOrder | None:
    """آخرین سفارشی که این کاربر منتظر ارسال رسیده."""
    for order in reversed(list(_orders.values())):
        if order.telegram_id == telegram_id and order.status == "awaiting_receipt":
            return order
    return None
