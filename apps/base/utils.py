import datetime
import os
import uuid
from urllib.parse import unquote

from fastapi import UploadFile, HTTPException
from typing import Optional, Tuple

from apps.base.dependencies import IPRateLimit
from apps.base.models import FileCodes
from core.settings import settings
from core.utils import (
    CODE_GENERATE_ALPHABETS,
    get_random_num,
    get_random_string,
    max_save_times_desc,
    normalize_code_generate_type,
    sanitize_filename,
    get_now,
)


def validate_expire_style(expire_style: str) -> str:
    """校验过期方式是否在管理员配置的白名单内。"""
    if expire_style not in settings.expire_style:
        raise HTTPException(status_code=400, detail="过期时间类型错误")
    return expire_style


async def build_file_path(
    file_name: str, file_uuid: str
) -> Tuple[str, str, str, str, str]:
    """Single source of storage path generation (date dir + UUID), shared by
    regular, chunked, and presigned uploads.

    Always use get_now() (UTC+8); do not switch to server-local time.
    """
    today = await get_now()
    storage_path = settings.storage_path.strip("/")
    filename = await sanitize_filename(unquote(file_name or ""))
    base_path = f"share/data/{today.strftime('%Y/%m/%d')}/{file_uuid}"
    path = f"{storage_path}/{base_path}" if storage_path else base_path
    prefix, suffix = os.path.splitext(filename)
    save_path = f"{path}/{prefix}{suffix}"
    return path, suffix, prefix, filename, save_path


async def get_file_path_name(file: UploadFile) -> Tuple[str, str, str, str, str]:
    return await build_file_path(file.filename or "", uuid.uuid4().hex)


async def get_chunk_file_path_name(
    file_name: str, upload_id: str
) -> Tuple[str, str, str, str, str]:
    return await build_file_path(file_name, upload_id)


async def get_expire_info(
    expire_value: int, expire_style: str
) -> Tuple[Optional[datetime.datetime], int, int, str]:
    expired_count, used_count = -1, 0
    now = await get_now()
    code = None

    # max_save_seconds <= 0 表示不限制最长保存时间（永久）
    max_save_seconds = settings.max_save_seconds
    max_timedelta = (
        datetime.timedelta(seconds=max_save_seconds) if max_save_seconds > 0 else None
    )

    expire_styles = {
        "day": lambda: now + datetime.timedelta(days=expire_value),
        "hour": lambda: now + datetime.timedelta(hours=expire_value),
        "minute": lambda: now + datetime.timedelta(minutes=expire_value),
        # 月按 30 天、年按 365 天计，与前端展示/上限换算保持一致
        "week": lambda: now + datetime.timedelta(weeks=expire_value),
        "month": lambda: now + datetime.timedelta(days=expire_value * 30),
        "year": lambda: now + datetime.timedelta(days=expire_value * 365),
        "custom": lambda: now + datetime.timedelta(seconds=expire_value),
        "count": lambda: (now + datetime.timedelta(days=1), expire_value),
        "forever": lambda: (None, None),
    }

    if expire_style in expire_styles:
        try:
            result = expire_styles[expire_style]()
        except OverflowError:
            raise HTTPException(status_code=400, detail="过期时间过长")
        if isinstance(result, tuple):
            expired_at, extra = result
            if expire_style == "count":
                expired_count = extra
        else:
            expired_at = result
        if expired_at and max_timedelta and expired_at - now > max_timedelta:
            limit_zh, _ = await max_save_times_desc(max_save_seconds)
            raise HTTPException(status_code=403, detail=f"{limit_zh}，可换用其他方式")
    else:
        expired_at = now + datetime.timedelta(days=1)

    if not code:
        code = await get_random_code()

    return expired_at, expired_count, used_count, code


def get_code_generate_type() -> str:
    return normalize_code_generate_type(getattr(settings, "code_generate_type", "secret"))


async def get_random_code(style: str | None = None) -> str:
    code_style = normalize_code_generate_type(style or get_code_generate_type())

    while True:
        if code_style == "number":
            code = await get_random_num()
        else:
            code = await get_random_string(CODE_GENERATE_ALPHABETS[code_style])
        if not await FileCodes.filter(code=code).exists():
            return str(code)


ip_limit = {
    "error": IPRateLimit(count=settings.error_count, minutes=settings.error_minute),
    "metadata": IPRateLimit(count=settings.error_count, minutes=settings.error_minute),
    "upload": IPRateLimit(count=settings.upload_count, minutes=settings.upload_minute),
    "login": IPRateLimit(count=settings.login_count, minutes=settings.login_minute),
}
