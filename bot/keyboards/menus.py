from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from plans import PLANS


def main_menu() -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text="🛍️ خرید اشتراک ویژه", callback_data="buy")],
        [InlineKeyboardButton(text="📦 اشتراک‌های من", callback_data="my_accounts")],
        [InlineKeyboardButton(text="🔄 تمدید اشتراک", callback_data="renew")],
        [InlineKeyboardButton(text="🎧 پشتیبانی", callback_data="support")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


PLAN_EMOJIS = ["🥉", "🥈", "🥇", "💎"]


def plans_menu() -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(
            text=f"{PLAN_EMOJIS[i % len(PLAN_EMOJIS)]} {p['title']} — {p['price_toman']:,} تومان",
            callback_data=f"plan:{p['id']}",
        )]
        for i, p in enumerate(PLANS)
    ]
    rows.append([InlineKeyboardButton(text="⬅️ بازگشت", callback_data="back_home")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def payment_confirm_menu(plan_id: str) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text="⬅️ بازگشت", callback_data="buy")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def admin_review_menu(order_id: str) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(text="✅ تایید و صدور اکانت", callback_data=f"admin_approve:{order_id}"),
            InlineKeyboardButton(text="❌ رد کردن", callback_data=f"admin_reject:{order_id}"),
        ],
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)
