"""Tests for code-generate types, config export/import and data backup helpers."""
import asyncio
import io
import json
import sqlite3
import unittest
import zipfile
from pathlib import Path

import pytest
from fastapi import HTTPException

import core.database as database
import core.settings as core_settings
from apps.admin import backup as backup_module
from apps.base.models import FileCodes
from apps.base.setup_wizard import build_setup_page, parse_setup_options
from apps.base.utils import get_code_generate_type, get_random_code
from apps.base import views
from core.settings import settings
from tests.helpers import close_db, init_memory_db
from tests.test_integration_journey import _login


class CodeGenerateTypeTests(unittest.TestCase):
    def setUp(self):
        self._original_user_config = dict(settings.user_config)

    def tearDown(self):
        settings.user_config = self._original_user_config

    def test_setup_wizard_supports_letter_and_lower(self):
        page = build_setup_page()
        for value in ("number", "letter", "lower", "secret"):
            self.assertIn(f'<option value="{value}"', page)
        for value in ("number", "letter", "lower", "secret"):
            options = parse_setup_options(
                {"expire_style": ["day"], "code_generate_type": value}
            )
            self.assertEqual(options["code_generate_type"], value)
        self.assertEqual(
            parse_setup_options(
                {"expire_style": ["day"], "code_generate_type": "string"}
            )["code_generate_type"],
            "secret",
        )
        with self.assertRaises(ValueError):
            parse_setup_options(
                {"expire_style": ["day"], "code_generate_type": "symbols"}
            )

    def test_normalized_type_aliases(self):
        settings.user_config = {"code_generate_type": "string"}
        self.assertEqual(get_code_generate_type(), "secret")
        settings.user_config = {"code_generate_type": "num"}
        self.assertEqual(get_code_generate_type(), "number")
        settings.user_config = {"code_generate_type": "letter"}
        self.assertEqual(get_code_generate_type(), "letter")
        settings.user_config = {"code_generate_type": "lower"}
        self.assertEqual(get_code_generate_type(), "lower")

    def test_random_code_styles(self):
        asyncio.run(self._run_styles())

    async def _run_styles(self):
        await init_memory_db()
        try:
            patterns = {
                "number": r"^\d{5}$",
                "letter": r"^[A-Z]{5}$",
                "lower": r"^[a-z]{5}$",
                "secret": r"^[A-Z0-9]{5}$",
            }
            for style, pattern in patterns.items():
                for _ in range(20):
                    code = await get_random_code(style)
                    self.assertRegex(code, pattern)

            # 旧别名保持兼容
            self.assertRegex(await get_random_code("num"), patterns["number"])
            self.assertRegex(await get_random_code("string"), patterns["secret"])

            await FileCodes.create(code="ABCDE", text="letter-code")
            has, found = await views.get_code_file_by_code("abcde")
            self.assertTrue(has)
            self.assertEqual(found.code, "ABCDE")
        finally:
            await close_db()


@pytest.mark.usefixtures("initialized_client")
async def test_config_export_and_import_roundtrip(client):
    token = await _login(client)
    headers = {"Authorization": f"Bearer {token}"}

    export_resp = await client.get("/admin/config/export", headers=headers)
    assert export_resp.status_code == 200
    assert "attachment" in export_resp.headers["content-disposition"]
    envelope = export_resp.json()
    assert envelope["type"] == "config"
    assert envelope["app"] == "FileCodeBox"
    assert "jwt_secret" not in envelope["config"]
    assert envelope["config"]["admin_token"]

    # 同哈希导入不应触发密码变更/会话失效
    import_resp = await client.post(
        "/admin/config/import", json=envelope, headers=headers
    )
    assert import_resp.status_code == 200, import_resp.text
    assert import_resp.json()["detail"]["password_changed"] is False

    changed = {
        **envelope,
        "config": {
            **envelope["config"],
            "name": "restored-name",
            "code_generate_type": "letter",
            "default_theme_skin": "clone",
        },
    }
    import_resp = await client.post("/admin/config/import", json=changed, headers=headers)
    assert import_resp.status_code == 200, import_resp.text

    config_resp = await client.get("/admin/config/get", headers=headers)
    detail = config_resp.json()["detail"]
    assert detail["name"] == "restored-name"
    assert detail["code_generate_type"] == "letter"
    assert detail["default_theme_skin"] == "clone"
    assert detail["admin_token"] == ""

    bad = {
        **envelope,
        "config": {**envelope["config"], "code_generate_type": "symbols"},
    }
    bad_resp = await client.post("/admin/config/import", json=bad, headers=headers)
    assert bad_resp.status_code == 400

    invalid_resp = await client.post(
        "/admin/config/import", json={"foo": "bar"}, headers=headers
    )
    assert invalid_resp.status_code == 400


def _create_fake_db(path: Path) -> None:
    conn = sqlite3.connect(str(path))
    try:
        conn.execute("CREATE TABLE filecodes (id INTEGER PRIMARY KEY, code TEXT)")
        conn.execute("CREATE TABLE keyvalue (id INTEGER PRIMARY KEY, key TEXT, value TEXT)")
        conn.execute("INSERT INTO filecodes (code) VALUES ('ABCDE')")
        conn.execute(
            "INSERT INTO keyvalue (key, value) VALUES ('settings', '{}')"
        )
        conn.commit()
    finally:
        conn.close()


def test_data_backup_archive_roundtrip_and_validation(monkeypatch, tmp_path):
    data_root = tmp_path / "data"
    (data_root / "share" / "data" / "2026" / "12" / "23" / "u1").mkdir(parents=True)
    (data_root / "share" / "data" / "2026" / "12" / "23" / "u1" / "hello.txt").write_text(
        "hello", encoding="utf-8"
    )
    # 未完成分片不应进入备份
    (data_root / "share" / "data" / "2026" / "12" / "23" / "u1" / "chunks").mkdir()
    (data_root / "share" / "data" / "2026" / "12" / "23" / "u1" / "chunks" / "0.part").write_bytes(b"x")
    (data_root / "local").mkdir(parents=True)
    (data_root / "local" / "ref.txt").write_text("local-ref", encoding="utf-8")
    db_path = data_root / "filecodebox.db"
    _create_fake_db(db_path)

    monkeypatch.setattr(core_settings, "data_root", data_root)
    monkeypatch.setattr(database, "_DB_FILE", str(db_path))
    monkeypatch.setitem(settings.user_config, "storage_path", "")

    archive_path, filename, manifest = backup_module.build_data_backup_archive()
    try:
        assert filename.startswith("filecodebox-data-")
        assert manifest["files_count"] == 1
        assert manifest["local_share_count"] == 1
        with zipfile.ZipFile(archive_path) as zf:
            names = set(zf.namelist())
            assert "manifest.json" in names
            assert "filecodebox.db" in names
            assert "share/data/2026/12/23/u1/hello.txt" in names
            assert "local/ref.txt" in names
            assert not any("/chunks/" in name for name in names)
    finally:
        backup_module.shutil.rmtree(archive_path.parent, ignore_errors=True)

    # Rebuild a fresh archive for extraction test because the temp dir was removed.
    archive_path, _, _ = backup_module.build_data_backup_archive()
    try:
        with open(archive_path, "rb") as file_obj:
            extract_dir, extracted_manifest = backup_module.extract_and_validate_data_backup(
                file_obj, str(data_root)
            )
        try:
            assert extracted_manifest["storage_path"] == ""
            assert (extract_dir / "filecodebox.db").is_file()
            assert (
                extract_dir / "share" / "data" / "2026" / "12" / "23" / "u1" / "hello.txt"
            ).read_text(encoding="utf-8") == "hello"
            assert (extract_dir / "local" / "ref.txt").is_file()
        finally:
            backup_module.shutil.rmtree(extract_dir, ignore_errors=True)
    finally:
        backup_module.shutil.rmtree(archive_path.parent, ignore_errors=True)


def _zip_bytes(entries: dict[str, bytes]) -> io.BytesIO:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as zf:
        for name, content in entries.items():
            zf.writestr(name, content)
    buffer.seek(0)
    return buffer


def test_data_backup_rejects_zip_slip_and_invalid_db(tmp_path):
    manifest = json.dumps(
        {"app": "FileCodeBox", "type": "data", "storage_path": ""}
    ).encode()
    with pytest.raises(HTTPException) as exc_info:
        backup_module.extract_and_validate_data_backup(
            _zip_bytes({"manifest.json": manifest, "../evil.txt": b"x"}),
            str(tmp_path),
        )
    assert exc_info.value.status_code == 400

    # 损坏的数据库内容应被拒绝
    with pytest.raises(HTTPException) as exc_info:
        backup_module.extract_and_validate_data_backup(
            _zip_bytes(
                {
                    "manifest.json": manifest,
                    "filecodebox.db": b"not a sqlite database",
                }
            ),
            str(tmp_path),
        )
    assert exc_info.value.status_code == 400

    # 缺少表结构的 sqlite 也应被拒绝
    bad_db_path = tmp_path / "bad.db"
    conn = sqlite3.connect(str(bad_db_path))
    conn.execute("CREATE TABLE unrelated (id INTEGER)")
    conn.commit()
    conn.close()
    with pytest.raises(HTTPException) as exc_info:
        backup_module.extract_and_validate_data_backup(
            _zip_bytes(
                {
                    "manifest.json": manifest,
                    "filecodebox.db": bad_db_path.read_bytes(),
                }
            ),
            str(tmp_path),
        )
    assert exc_info.value.status_code == 400

    # 未清理的临时目录不应残留
    assert list(tmp_path.glob(".restore-*")) == []


def test_data_stats_reports_sizes(monkeypatch, tmp_path):
    data_root = tmp_path / "data"
    (data_root / "share" / "data" / "2026" / "12" / "23" / "u1").mkdir(parents=True)
    (data_root / "share" / "data" / "2026" / "12" / "23" / "u1" / "a.bin").write_bytes(
        b"12345"
    )
    db_path = data_root / "filecodebox.db"
    _create_fake_db(db_path)
    monkeypatch.setattr(core_settings, "data_root", data_root)
    monkeypatch.setattr(database, "_DB_FILE", str(db_path))
    monkeypatch.setitem(settings.user_config, "storage_path", "")
    monkeypatch.setitem(settings.user_config, "file_storage", "local")

    stats = asyncio.run(backup_module.collect_data_stats())
    assert stats["files_count"] == 1
    assert stats["files_size"] == 5
    assert stats["db_size"] == db_path.stat().st_size
    assert stats["storage_method"] == "local"
    assert stats["total_size"] >= stats["files_size"] + stats["db_size"]
