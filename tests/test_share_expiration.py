import pytest

from apps.base.setup_wizard import parse_setup_options
from core.settings import settings


@pytest.fixture
def share_client(initialized_client, monkeypatch):
    monkeypatch.setitem(
        settings.user_config,
        "expire_style",
        ["day", "hour", "minute", "week", "month", "year", "custom", "forever", "count"],
    )
    return initialized_client


@pytest.mark.parametrize(
    ("max_seconds", "expire_value", "expire_style", "expected_detail"),
    [
        (604800, 8, "day", "最长保存时间：7天，可换用其他方式"),
        (604800, 8, "week", "最长保存时间：7天，可换用其他方式"),
        (36 * 3600, 37, "hour", "最长保存时间：1天12小时，可换用其他方式"),
        (36 * 3600, 36 * 3600 + 1, "custom", "最长保存时间：1天12小时，可换用其他方式"),
        (30 * 86400, 2, "month", "最长保存时间：30天，可换用其他方式"),
        (365 * 86400, 2, "year", "最长保存时间：365天，可换用其他方式"),
    ],
)
async def test_share_rejects_expiration_above_limit(
    share_client, monkeypatch, max_seconds, expire_value, expire_style, expected_detail
):
    monkeypatch.setitem(settings.user_config, "max_save_seconds", max_seconds)
    response = await share_client.post(
        "/share/text/",
        data={"text": "expiration limit", "expire_value": expire_value, "expire_style": expire_style},
    )
    assert response.status_code == 403, response.text
    assert response.json()["detail"] == expected_detail


@pytest.mark.parametrize(
    ("max_seconds", "expire_value", "expire_style"),
    [
        (604800, 7, "day"),
        (604800, 1, "week"),
        (2592000, 1, "month"),
        (31536000, 1, "year"),
        (604800, 604800, "custom"),
        (36 * 3600, 36, "hour"),
        (0, 7, "day"),
        # 0 表示不限制最长保存时间
        (0, 100, "year"),
        (0, 10**9, "custom"),
        # 永久有效不受最长保存时间限制
        (3600, 1, "forever"),
    ],
)
async def test_share_accepts_expiration_at_limit(
    share_client, monkeypatch, max_seconds, expire_value, expire_style
):
    monkeypatch.setitem(settings.user_config, "max_save_seconds", max_seconds)
    response = await share_client.post(
        "/share/text/",
        data={"text": "expiration limit", "expire_value": expire_value, "expire_style": expire_style},
    )
    assert response.status_code == 200, response.text


def test_setup_options_support_new_time_units_and_forever_default():
    defaults = parse_setup_options({"expire_style": ["day"]})
    assert defaults["max_save_seconds"] == 0

    week_options = parse_setup_options(
        {"expire_style": ["week"], "save_time_value": "2", "save_time_unit": "week"}
    )
    assert week_options["max_save_seconds"] == 2 * 7 * 86400

    month_options = parse_setup_options(
        {"expire_style": ["month"], "save_time_value": "1", "save_time_unit": "month"}
    )
    assert month_options["max_save_seconds"] == 30 * 86400

    forever_options = parse_setup_options(
        {"expire_style": ["forever"], "save_time_value": "5", "save_time_unit": "forever"}
    )
    assert forever_options["max_save_seconds"] == 0
