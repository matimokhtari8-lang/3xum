import uuid as uuid_lib

from aiogram import Router, F
from aiogram.types import CallbackQuery, BufferedInputFile

from config import settings
from plans import get_plan
from services.orders import get_order, set_status
from services.panel_client import create_vpn_account
from services.qr import make_qr_bytes

router = Router()


def _is_admin(user_id: int) -> bool:
    return user_id in settings.admin_ids


@router.callback_query(F.data.startswith("admin_approve:"))
async def admin_approve(callback: CallbackQuery):
    if not _is_admin(callback.from_user.id):
        await callback.answer("⛔️ این دکمه فقط برای ادمین‌هاست", show_alert=True)
        return

    order_id = callback.data.split(":")[1]
    order = get_order(order_id)
    if not order:
        await callback.answer("سفارش پیدا نشد (شاید قبلاً پردازش شده)", show_alert=True)
        return

    if order.status == "approved":
        await callback.answer("این سفارش قبلاً تایید شده", show_alert=True)
        return

    plan = get_plan(order.plan_id)
    if not plan:
        await callback.answer("پلن این سفارش دیگه معتبر نیست", show_alert=True)
        return

    await callback.message.edit_caption(caption=callback.message.caption + "\n\n⏳ در حال ساخت اکانت...")

    username = f"tg_{order.telegram_id}_{uuid_lib.uuid4().hex[:6]}"
    try:
        account = await create_vpn_account(
            username=username,
            gb=plan["gb"],
            days=plan["days"],
            telegram_id=str(order.telegram_id),
        )
    except Exception as e:
        await callback.message.edit_caption(caption=callback.message.caption + f"\n\n❌ خطا در صدور اکانت: {e}")
        await callback.answer()
        return

    set_status(order_id, "approved")
    await callback.message.edit_caption(caption=callback.message.caption + "\n\n✅ تایید شد و اکانت صادر شد.")
    await callback.answer("اکانت با موفقیت صادر شد ✅")

    config_link = account.get("config_link") or account.get("subscription_url")
    buyer_text = (
        "🎉 <b>پرداخت شما تایید شد و اکانتت آماده‌ست!</b>\n\n"
        f"👤 نام کاربری: <code>{account['username']}</code>\n"
        f"🔗 لینک کانفیگ:\n<code>{config_link}</code>\n\n"
        f"📮 لینک ساب‌اسکریپشن (برای وارد کردن مستقیم در اپ):\n<code>{account.get('subscription_url')}</code>\n\n"
        "📱 می‌تونی از QR زیر هم توی اپلیکیشن (v2rayNG / Streisand / Hiddify و ...) استفاده کنی."
    )

    try:
        await callback.bot.send_message(chat_id=order.telegram_id, text=buyer_text, parse_mode="HTML")
        if config_link:
            qr_bytes = make_qr_bytes(config_link)
            await callback.bot.send_photo(
                chat_id=order.telegram_id,
                photo=BufferedInputFile(qr_bytes.read(), filename="config.png"),
                caption="🔳 اسکن کن و وصل شو!",
            )
    except Exception:
        pass


@router.callback_query(F.data.startswith("admin_reject:"))
async def admin_reject(callback: CallbackQuery):
    if not _is_admin(callback.from_user.id):
        await callback.answer("⛔️ این دکمه فقط برای ادمین‌هاست", show_alert=True)
        return

    order_id = callback.data.split(":")[1]
    order = get_order(order_id)
    if not order:
        await callback.answer("سفارش پیدا نشد", show_alert=True)
        return

    set_status(order_id, "rejected")
    await callback.message.edit_caption(caption=(callback.message.caption or "") + "\n\n❌ رد شد.")
    await callback.answer("سفارش رد شد")

    try:
        await callback.bot.send_message(
            chat_id=order.telegram_id,
            text="❌ متاسفانه پرداخت شما تایید نشد. لطفاً با پشتیبانی در ارتباط باش.",
        )
    except Exception:
        pass
