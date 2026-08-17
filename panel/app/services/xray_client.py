"""
لایه ارتباط با Xray-core.

Xray-core یک API داخلی (gRPC) داره که با فعال کردن بخش `api` و `stats` توی
کانفیگ خودِ Xray میشه بهش کاربر اضافه/حذف کرد و آمار مصرف گرفت -
دقیقاً همون روشی که Marzban/Pasargard استفاده می‌کنن.

این فایل یک لایه‌ی انتزاعی (Wrapper) می‌سازه تا API لایه‌ی بالاتر (routers)
مستقل از پیاده‌سازی gRPC باشه. پیاده‌سازی کامل گرم‌کریپ نیازمند stub های
پروتوباف خودِ Xray هست (app/proxyman/command, app/stats/command) که باید
از ریپوی XTLS/Xray-core گرفته و کامپایل بشن.
"""
from dataclasses import dataclass
from app.core.config import settings


@dataclass
class XrayUserPayload:
    uuid: str
    email: str          # Xray از این به عنوان شناسه‌ی داخلی کاربر استفاده می‌کنه
    protocol: str        # vmess | vless | trojan | shadowsocks
    inbound_tag: str     # تگ اینباند مقصد توی کانفیگ Xray


class XrayClient:
    def __init__(self, host: str = settings.XRAY_API_HOST, port: int = settings.XRAY_API_PORT):
        self.host = host
        self.port = port
        # TODO: اتصال واقعی gRPC اینجا برقرار میشه:
        # self.channel = grpc.insecure_channel(f"{host}:{port}")

    def add_user(self, payload: XrayUserPayload) -> bool:
        """
        اضافه کردن کاربر به اینباند مشخص روی Xray در حال اجرا،
        بدون نیاز به ری‌استارت سرویس (HandlerServiceStub.AlterInbound / AddUserOperation)
        """
        # TODO: پیاده‌سازی واقعی با پروتوباف Xray
        raise NotImplementedError("اتصال gRPC واقعی باید در فاز ۲ اضافه بشه")

    def remove_user(self, email: str, inbound_tag: str) -> bool:
        raise NotImplementedError("اتصال gRPC واقعی باید در فاز ۲ اضافه بشه")

    def get_user_traffic(self, email: str) -> int:
        """گرفتن مجموع بایت مصرفی کاربر از StatsService"""
        raise NotImplementedError("اتصال gRPC واقعی باید در فاز ۲ اضافه بشه")


xray_client = XrayClient()
