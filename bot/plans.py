"""
پلن‌های فروش نمونه.
در فاز بعد این لیست از خودِ پنل (API) خونده میشه تا ادمین بتونه
از داشبورد قیمت‌گذاری و حجم/مدت پلن‌ها رو تغییر بده.
"""

PLANS = [
    {"id": "p1", "title": "۳۰ گیگ / ۱ ماهه", "gb": 30, "days": 30, "price_toman": 89_000},
    {"id": "p2", "title": "۶۰ گیگ / ۱ ماهه", "gb": 60, "days": 30, "price_toman": 149_000},
    {"id": "p3", "title": "۱۲۰ گیگ / ۱ ماهه", "gb": 120, "days": 30, "price_toman": 249_000},
    {"id": "p4", "title": "نامحدود / ۱ ماهه", "gb": 0, "days": 30, "price_toman": 399_000},
]


def get_plan(plan_id: str) -> dict | None:
    return next((p for p in PLANS if p["id"] == plan_id), None)
