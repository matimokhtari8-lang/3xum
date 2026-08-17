"""
مدیریت واقعی Xray-core.

روش کار: به‌جای اتصال gRPC زنده (که نیاز به کامپایل پروتوباف‌های خودِ
Xray-core داره)، این ماژول یک فایل کانفیگ کامل بر اساس کاربرهای فعال دیتابیس
می‌سازه و پروسه‌ی Xray رو با اون کانفیگ اجرا/ری‌استارت می‌کنه.

هر بار که یک کاربر اضافه/حذف/غیرفعال بشه، sync_and_restart() صدا زده میشه:
  1. از دیتابیس همه‌ی کاربرهای active رو می‌خونه
  2. یک اینباند VLESS+WS با همه‌ی این کاربرها به‌عنوان client می‌سازه
  3. کانفیگ رو با `xray run -test` اعتبارسنجی می‌کنه
  4. اگر معتبر بود، پروسه‌ی قبلی Xray رو (اگر در حال اجراست) می‌کشه و
     نسخه‌ی جدید رو اجرا می‌کنه

محدودیت شناخته‌شده: هر تغییر باعث چند صدم ثانیه قطعی کوتاه برای همه‌ی
کاربرهای متصل می‌شه (چون کل پروسه ری‌استارت می‌شه، نه فقط یک کاربر
اضافه/حذف بشه). برای مقیاس بزرگ‌تر، جایگزینی با gRPC HandlerService
(همون روش 3x-ui) پیشنهاد می‌شه.
"""
from __future__ import annotations

import json
import logging
import os
import subprocess
import threading
from typing import Optional

from app.core.config import settings

logger = logging.getLogger("xray_manager")

_lock = threading.Lock()
_process: Optional[subprocess.Popen] = None


def build_config(users: list[dict]) -> dict:
    """
    users: لیستی از {"uuid": str, "email": str}
    خروجی: دیکشنری کامل کانفیگ Xray (قابل json.dump)
    """
    clients = [{"id": u["uuid"], "email": u["email"]} for u in users]

    return {
        "log": {"loglevel": "warning"},
        "inbounds": [
            {
                "tag": "matix-vless-ws",
                "listen": "0.0.0.0",
                "port": settings.XRAY_INBOUND_PORT,
                "protocol": "vless",
                "settings": {
                    "clients": clients,
                    "decryption": "none",
                },
                "streamSettings": {
                    "network": "ws",
                    "wsSettings": {"path": settings.XRAY_WS_PATH},
                },
                "sniffing": {
                    "enabled": True,
                    "destOverride": ["http", "tls"],
                },
            }
        ],
        "outbounds": [
            {"protocol": "freedom", "tag": "direct"},
            {"protocol": "blackhole", "tag": "block"},
        ],
    }


def write_config(users: list[dict]) -> str:
    config = build_config(users)
    path = settings.XRAY_CONFIG_PATH
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    return path


def validate_config(path: str) -> tuple[bool, str]:
    """کانفیگ رو با خودِ Xray اعتبارسنجی می‌کنه بدون اجرای واقعی."""
    try:
        result = subprocess.run(
            [settings.XRAY_BIN_PATH, "run", "-test", "-config", path],
            capture_output=True,
            text=True,
            timeout=15,
        )
        ok = result.returncode == 0
        output = (result.stdout or "") + (result.stderr or "")
        return ok, output
    except FileNotFoundError:
        return False, f"Xray binary not found at {settings.XRAY_BIN_PATH}"
    except subprocess.TimeoutExpired:
        return False, "Xray config validation timed out"


def _stop_locked():
    global _process
    if _process and _process.poll() is None:
        _process.terminate()
        try:
            _process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            _process.kill()
    _process = None


def start_locked(path: str):
    global _process
    _process = subprocess.Popen(
        [settings.XRAY_BIN_PATH, "run", "-config", path],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )


def sync_and_restart(users: list[dict]) -> tuple[bool, str]:
    """نقطه‌ی ورود اصلی: دیتابیس -> کانفیگ -> اعتبارسنجی -> ری‌استارت."""
    path = write_config(users)
    ok, output = validate_config(path)
    if not ok:
        logger.error("Xray config validation failed: %s", output)
        return False, output

    with _lock:
        _stop_locked()
        start_locked(path)

    return True, "Xray restarted with %d active user(s)" % len(users)


def is_running() -> bool:
    with _lock:
        return _process is not None and _process.poll() is None


def stop():
    with _lock:
        _stop_locked()
