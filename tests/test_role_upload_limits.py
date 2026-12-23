"""Role-based single-file upload limits: guest and admin have independent caps."""
import io

import pytest

from tests.test_integration_journey import _login, _set_db_config

KIB = 1024


async def _upload(client, payload, headers=None):
    return await client.post(
        "/share/file/",
        data={"expire_value": "1", "expire_style": "day"},
        files={"file": ("role.bin", io.BytesIO(payload), "application/octet-stream")},
        headers=headers or {},
    )


@pytest.mark.usefixtures("initialized_client")
async def test_guest_and_admin_limits_are_independent(client):
    await _set_db_config("upload_size", 10 * KIB)
    await _set_db_config("guest_upload_size", 2 * KIB)
    await _set_db_config("admin_upload_size", 6 * KIB)
    token = await _login(client)
    admin_headers = {"Authorization": f"Bearer {token}"}

    assert (await _upload(client, b"g" * (2 * KIB))).status_code == 200
    assert (await _upload(client, b"g" * (3 * KIB))).status_code == 403
    # 无效 Token 不能继承管理员上限，按游客上限处理
    assert (
        await _upload(client, b"g" * (3 * KIB), {"Authorization": "Bearer invalid"})
    ).status_code == 403

    assert (await _upload(client, b"a" * (5 * KIB), admin_headers)).status_code == 200
    assert (await _upload(client, b"a" * (7 * KIB), admin_headers)).status_code == 403


@pytest.mark.usefixtures("initialized_client")
async def test_zero_role_limit_falls_back_to_global(client):
    await _set_db_config("upload_size", 4 * KIB)
    await _set_db_config("guest_upload_size", 0)
    await _set_db_config("admin_upload_size", 0)

    assert (await _upload(client, b"x" * (4 * KIB))).status_code == 200
    assert (await _upload(client, b"x" * (5 * KIB))).status_code == 403
