from typing import Any
# @Time    : 2023/8/15 09:51
# @Author  : Lan
# @File    : settings.py
# @Software: PyCharm
import os
from pathlib import Path

ADMIN_SESSION_EXPIRE_DEFAULT = 30 * 24 * 60 * 60
ADMIN_SESSION_EXPIRE_MIN = 24 * 60 * 60
ADMIN_SESSION_EXPIRE_MAX = 365 * 24 * 60 * 60

# 支持的过期方式：
# day/hour/minute/week/month/year 为固定时长（月按 30 天、年按 365 天计），
# custom 表示 expire_value 以秒为单位的自定义时长，
# forever 永久，count 按下载次数（同时有 1 天时间窗口）。
VALID_EXPIRE_STYLES = (
    "day",
    "hour",
    "minute",
    "week",
    "month",
    "year",
    "custom",
    "forever",
    "count",
)

BASE_DIR = Path(__file__).resolve().parent.parent
data_root = BASE_DIR / "data"

if not data_root.exists():
    data_root.mkdir(parents=True, exist_ok=True)

DEFAULT_CONFIG: dict[str, Any] = {
    "file_storage": "local",
    "storage_path": "",
    "storage_limit": 0,
    "name": "文件快递柜 - FileCodeBox",
    "description": "开箱即用的文件快传系统",
    "notify_title": "系统通知",
    "notify_content": '欢迎使用 FileCodeBox，本程序开源于 <a href="https://github.com/vastsa/FileCodeBox" target="_blank">Github</a> ，欢迎Star和Fork。',
    "page_explain": "请勿上传或分享违法内容。根据《中华人民共和国网络安全法》、《中华人民共和国刑法》、《中华人民共和国治安管理处罚法》等相关规定。 传播或存储违法、违规内容，会受到相关处罚，严重者将承担刑事责任。本站坚决配合相关部门，确保网络内容的安全，和谐，打造绿色网络环境。",
    "keywords": "FileCodeBox, 文件快递柜, 口令传送箱, 匿名口令分享文本, 文件",
    "s3_access_key_id": "",
    "s3_secret_access_key": "",
    "s3_bucket_name": "",
    "s3_endpoint_url": "",
    "s3_region_name": "auto",
    "s3_signature_version": "s3v2",
    "s3_hostname": "",
    "s3_addressing_style": "auto",
    "s3_proxy": 0,
    # 0 表示不限制最长保存时间（永久）
    "max_save_seconds": 0,
    "aws_session_token": "",
    "onedrive_domain": "",
    "onedrive_client_id": "",
    "onedrive_username": "",
    "onedrive_password": "",
    "onedrive_root_path": "filebox_storage",
    "onedrive_proxy": 0,
    "webdav_root_path": "filebox_storage",
    "webdav_proxy": 0,
    "admin_token": "",
    "jwt_secret": "",
    "admin_session_expire": ADMIN_SESSION_EXPIRE_DEFAULT,
    "open_upload": 1,
    "mcp_require_token": 0,
    "upload_size": 1024 * 1024 * 10,
    "guest_upload_size": 0,
    "admin_upload_size": 0,
    "allowed_file_types": ["*"],
    "expire_style": [
        "day",
        "hour",
        "minute",
        "week",
        "month",
        "year",
        "forever",
        "count",
        "custom",
    ],
    "code_generate_type": "secret",
    "upload_minute": 1,
    "enable_chunk": 0,
    "webdav_url": "",
    "webdav_password": "",
    "webdav_username": "",
    "opacity": 0.9,
    "background": "",
    "upload_count": 10,
    "themes_choices": [
        {
            "name": "2023",
            "key": "themes/2023",
            "author": "Lan",
            "version": "1.0",
        },
        {
            "name": "2024",
            "key": "themes/2024",
            "author": "Lan",
            "version": "1.0",
        },
    ],
    "themes_select": "themes/2024",
    "default_theme_skin": "default",
    "default_theme_mode": "system",
    "force_default_theme": 0,
    "file_edit_toggle_style": "pill",
    "error_minute": 1,
    "error_count": 10,
    "login_count": 5,
    "login_minute": 15,
    "server_workers": 1,
    "server_host": "0.0.0.0",
    "server_port": 12345,
    "base_path": os.environ.get("BASE_PATH", "").strip().strip("/"),
    "show_admin_addr": 0,
    "robots_text": "User-agent: *\nDisallow: /",
    "trusted_proxies": [],
    "chunk_expire_hours": 24,
    "opendal_scheme": "s3",
}


class Settings:
    def __init__(self, defaults=None):
        self.default_config = defaults or {}
        self.user_config = {}

    def __getattr__(self, attr):
        if attr in self.user_config:
            return self.user_config[attr]
        if attr in self.default_config:
            return self.default_config[attr]
        raise AttributeError(
            f"'{self.__class__.__name__}' object has no attribute '{attr}'"
        )

    def __setattr__(self, key, value):
        if key in ["default_config", "user_config"]:
            super().__setattr__(key, value)
        else:
            self.user_config[key] = value

    def unknown_keys(self, config: dict) -> list[str]:
        """Keys in `config` that DEFAULT_CONFIG does not define.

        Unknown keys silently fall through __getattr__ and crash later at the
        usage site; callers (refresh_settings) surface them at load time.
        """
        return sorted(k for k in config if k not in self.default_config)

    def items(self):
        return {**self.default_config, **self.user_config}.items()


settings = Settings(DEFAULT_CONFIG)


def get_upload_size_limit(is_admin: bool) -> int:
    """单文件大小上限：优先使用对应角色的独立上限（>0），否则回退到全局 upload_size。"""
    try:
        global_limit = max(0, int(getattr(settings, "upload_size", 0) or 0))
    except (TypeError, ValueError):
        global_limit = 0
    key = "admin_upload_size" if is_admin else "guest_upload_size"
    try:
        role_limit = int(getattr(settings, key, 0) or 0)
    except (TypeError, ValueError):
        role_limit = 0
    return role_limit if role_limit > 0 else global_limit
