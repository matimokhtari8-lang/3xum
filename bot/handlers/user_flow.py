from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart

from keyboards.menus import main_menu, plans_menu, payment_confirm_menu, admin_review_menu
from plans import get_plan
from config import settings
from services.orders import create_order, find_awaiting_order_for_user, set_receipt

router = Router()

WELCOME_TEXT = (
    "👋 <b>به ربات فروش Matix خوش اومدی!</b>\n\n"
    "🚀 اتصال پرسرعت و پایدار\n"
    "🔒 امنیت و حریم خصوصی کامل\n"
    "⚡️ صدور آنی بعد از تایید پرداخت\n\n"
    "از پایین یکی از گزینه‌ها رو انتخاب کن 👇"
)


@router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(WELCOME_TEXT, reply_markup=main_menu())


@router.callback_query(F.data == "back_home")
async def back_home(callback: CallbackQuery):
    await callback.message.edit_text(WELCOME_TEXT, reply_markup=main_menu())


@router.callback_query(F.data == "buy")
async def show_plans(callback: CallbackQuery):
    await callback.message.edit_text(
        "✨ یکی از پلن‌های زیر رو انتخاب کن:",
        reply_markup=plans_menu(),
    )


@router.callback_query(F.data.startswith("plan:"))
async def show_payment_info(callback: CallbackQuery):
    plan_id = callback.data.split(":")[1]
    plan = get_plan(plan_id)
    if not plan:
        await callback.answer("این پلن موجود نیست", show_alert=True)
        return

    create_order(
        telegram_id=callback.from_user.id,
        telegram_username=callback.from_user.username,
        plan_id=plan_id,
    )

    text = (
        f"🧾 <b>پلن انتخابی:</b> {plan['title']}\n"
        f"💰 <b>مبلغ:</b> {plan['price_toman']:,} تومان\n\n"
        "💳 لطفاً مبلغ رو به شماره کارت زیر واریز کن:\n"
        f"<code>{settings.CARD_NUMBER}</code>\n"
        f"به نام: {settings.CARD_HOLDER_NAME}\n\n"
        "📸 بعد از واریز، <b>عکس رسید</b> رو همین‌جا برام بفرست.\n"
        "به محض تایید ادمین، اکانتت به‌صورت خودکار ساخته و همین‌جا برات ارسال می‌شه."
    )
    await callback.message.edit_text(text, reply_markup=payment_confirm_menu(plan_id), parse_mode="HTML")


@router.message(F.photo)
async def receive_receipt(message: Message):
    order = find_awaiting_order_for_user(message.from_user.id)
    if not order:
        return  # عکسی که ربط به هیچ سفارش بازی نداره - نادیده می‌گیریم

    file_id = message.photo[-1].file_id
    set_receipt(order.order_id, file_id)

    await message.answer(
        "✅ رسید دریافت شد و برای ادمین ارسال شد.\n"
        "⏳ لطفاً منتظر تایید بمون، بلافاصله بعد از تایید، کانفیگ برات ارسال می‌شه."
    )

    plan = get_plan(order.plan_id)
    plan_line = f"📦 پلن: {plan['title']}\n💰 مبلغ: {plan['price_toman']:,} تومان\n" if plan else f"📦 پلن: {order.plan_id}\n"
    admin_text = (
        "🆕 <b>سفارش جدید در انتظار تایید</b>\n\n"
        f"👤 کاربر: @{order.telegram_username or '---'} (<code>{order.telegram_id}</code>)\n"
        f"{plan_line}"
        f"🆔 شناسه سفارش: <code>{order.order_id}</code>"
    )

    for admin_id in settings.admin_ids:
        try:
            await message.bot.send_photo(
                chat_id=admin_id,
                photo=file_id,
                caption=admin_text,
                parse_mode="HTML",
                reply_markup=admin_review_menu(order.order_id),
            )
        except Exception:
            pass


@router.callback_query(F.data == "support")
async def support(callback: CallbackQuery):
    await callback.message.edit_text(
        "🎧 برای پشتیبانی به آیدی زیر پیام بده:\n@your_support_id",
        reply_markup=main_menu(),
    )
