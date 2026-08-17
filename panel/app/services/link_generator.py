import base64
import json
from urllib.parse import urlencode

from app.core.config import settings


def make_vmess_link(remark: str, address: str, port: int, uuid: str, network: str = "ws", path: str = "/", tls: str = "tls") -> str:
    payload = {
        "v": "2", "ps": remark, "add": address, "port": str(port),
        "id": uuid, "aid": "0", "net": network, "type": "none",
        "host": address, "path": path, "tls": tls,
    }
    raw = base64.b64encode(json.dumps(payload).encode()).decode()
    return f"vmess://{raw}"


def make_vless_link(remark: str, address: str, port: int, uuid: str, network: str = "tcp", security: str = "reality", extra: dict | None = None) -> str:
    params = {"type": network, "security": security}
    if extra:
        params.update(extra)
    query = urlencode(params)
    return f"vless://{uuid}@{address}:{port}?{query}#{remark}"


def make_trojan_link(remark: str, address: str, port: int, password: str, extra: dict | None = None) -> str:
    params = extra or {"security": "tls"}
    query = urlencode(params)
    return f"trojan://{password}@{address}:{port}?{query}#{remark}"


def build_subscription_content(links: list[str]) -> str:
    """محتوای صفحه ساب‌اسکریپشن: لیست لینک‌ها با base64 (فرمت استاندارد کلاینت‌ها)"""
    joined = "\n".join(links)
    return base64.b64encode(joined.encode()).decode()


def subscription_url_for(token: str) -> str:
    return f"{settings.XRAY_SUBSCRIPTION_URL_PREFIX.rstrip('/')}/{token}"


def vless_link_for_user(username: str, uuid: str) -> str:
    """لینک vless مطابق دقیق با اینباند ساخته‌شده در xray_manager.build_config"""
    extra = {
        "type": "ws",
        "path": settings.XRAY_WS_PATH,
        "host": settings.XRAY_PUBLIC_HOST,
        "security": "none",
    }
    return make_vless_link(
        remark=username,
        address=settings.XRAY_PUBLIC_HOST,
        port=settings.XRAY_INBOUND_PORT,
        uuid=uuid,
        network="ws",
        security="none",
        extra=extra,
    )
