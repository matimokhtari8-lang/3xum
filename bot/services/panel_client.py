import httpx
from config import settings

_token_cache: dict = {"token": None}


async def _get_token() -> str:
    if _token_cache["token"]:
        return _token_cache["token"]

    async with httpx.AsyncClient() as client:
        resp = await client.post(
            f"{settings.PANEL_BASE_URL}/api/auth/login",
            json={"username": settings.PANEL_ADMIN_USERNAME, "password": settings.PANEL_ADMIN_PASSWORD},
        )
        resp.raise_for_status()
        token = resp.json()["access_token"]
        _token_cache["token"] = token
        return token


async def create_vpn_account(username: str, gb: float, days: int, telegram_id: str) -> dict:
    """بعد از تایید پرداخت، این تابع اکانت رو روی پنل Matix می‌سازه"""
    token = await _get_token()
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            f"{settings.PANEL_BASE_URL}/api/users/",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "username": username,
                "data_limit_gb": gb,
                "expire_days": days,
                "telegram_id": telegram_id,
            },
        )
        resp.raise_for_status()
        return resp.json()


async def renew_vpn_account(username: str, extra_days: int, extra_gb: float = 0) -> dict:
    token = await _get_token()
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            f"{settings.PANEL_BASE_URL}/api/users/{username}/renew",
            headers={"Authorization": f"Bearer {token}"},
            params={"extra_days": extra_days, "extra_gb": extra_gb},
        )
        resp.raise_for_status()
        return resp.json()
