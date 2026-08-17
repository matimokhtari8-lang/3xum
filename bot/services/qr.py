import io
import qrcode


def make_qr_bytes(data: str) -> io.BytesIO:
    """یک عکس QR از روی لینک کانفیگ می‌سازه و به‌صورت بایت برمی‌گردونه (برای ارسال در تلگرام)."""
    img = qrcode.make(data)
    buf = io.BytesIO()
    buf.name = "config.png"
    img.save(buf, "PNG")
    buf.seek(0)
    return buf
