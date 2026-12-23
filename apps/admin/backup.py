"""Admin config export/import and full data backup/restore helpers.

Config backup and data backup are intentionally separate artifacts:

* config backup: a small JSON file with the ``settings`` row (except the
  instance-internal ``jwt_secret``), restorable without touching files.
* data backup: a ZIP containing a consistent SQLite snapshot, uploaded files
  under the configured local storage root and local-share references under
  ``data/local``. Restoring requires replacing the live database while the app
  is running, so the database connection is closed and rebuilt around the swap.
"""
from __future__ import annotations

import asyncio
import datetime
import json
import os
import shutil
import sqlite3
import tempfile
import uuid
import zipfile
from pathlib import Path
from typing import Any, BinaryIO

from fastapi import HTTPException
from tortoise import Tortoise

import core.database as database
import core.settings as core_settings
from apps.base.config import refresh_settings
from core.logger import logger
from core.security import INTERNAL_CONFIG_KEYS
from core.settings import settings
from core.version import APP_VERSION

BACKUP_APP = "FileCodeBox"
BACKUP_TYPE_CONFIG = "config"
BACKUP_TYPE_DATA = "data"
MAX_ZIP_ENTRIES = 200_000
SKIPPED_UPLOAD_DIRS = {"chunks"}
SKIPPED_UPLOAD_SUFFIXES = (".merging",)
CONFIG_IMPORT_IGNORED_KEYS = {"themes_choices"}

_restore_lock = asyncio.Lock()


def _now_utc8() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8)))


def _timestamp() -> str:
    return _now_utc8().strftime("%Y%m%d-%H%M%S")


def config_export_filename() -> str:
    return f"filecodebox-config-{_timestamp()}.json"


def data_export_filename() -> str:
    return f"filecodebox-data-{_timestamp()}.zip"


async def build_config_export() -> dict:
    """Serialize current settings for backup (admin password hash included)."""
    config = dict(settings.items())
    for key in INTERNAL_CONFIG_KEYS:
        config.pop(key, None)
    return {
        "app": BACKUP_APP,
        "type": BACKUP_TYPE_CONFIG,
        "version": APP_VERSION,
        "exported_at": _now_utc8().isoformat(timespec="seconds"),
        "config": config,
    }


def extract_config_import_payload(data: Any) -> dict:
    """Accept either the export envelope or a raw settings dict."""
    if not isinstance(data, dict):
        raise HTTPException(status_code=400, detail="配置文件格式错误")
    if data.get("type") not in (None, BACKUP_TYPE_CONFIG):
        raise HTTPException(status_code=400, detail="不是有效的 FileCodeBox 配置备份文件")
    if "config" in data:
        payload = data.get("config")
        if not isinstance(payload, dict):
            raise HTTPException(status_code=400, detail="配置文件格式错误")
    else:
        payload = data

    cleaned = {
        key: value
        for key, value in payload.items()
        if key in settings.default_config and key not in CONFIG_IMPORT_IGNORED_KEYS
    }
    if not cleaned:
        raise HTTPException(status_code=400, detail="配置文件中没有可导入的配置项")
    return cleaned


def _normalize_storage_path(value: Any) -> str:
    text = str(value or "").replace("\\", "/").strip().strip("/")
    if not text:
        return ""
    parts = [part for part in text.split("/") if part not in ("", ".")]
    if not parts or any(part == ".." for part in parts) or ":" in parts[0]:
        raise ValueError("storage_path 配置不合法")
    return "/".join(parts)


def _get_data_paths() -> tuple[Path, str, Path, Path]:
    root = Path(core_settings.data_root)
    storage_path = _normalize_storage_path(getattr(settings, "storage_path", ""))
    share_dir = root / storage_path / "share" if storage_path else root / "share"
    local_dir = root / "local"
    return root, storage_path, share_dir, local_dir


def _walk_tree(path: Path, skip_dirs: set[str] | None = None) -> tuple[int, int]:
    count = 0
    total = 0
    if not path.exists():
        return count, total
    for current_root, dirs, names in os.walk(path):
        if skip_dirs:
            dirs[:] = [name for name in dirs if name not in skip_dirs]
        for name in names:
            if name.endswith(SKIPPED_UPLOAD_SUFFIXES):
                continue
            file_path = os.path.join(current_root, name)
            try:
                if os.path.islink(file_path) or not os.path.isfile(file_path):
                    continue
                total += os.path.getsize(file_path)
                count += 1
            except OSError:
                continue
    return count, total


async def collect_data_stats() -> dict:
    def _collect() -> dict:
        _, storage_path, share_dir, local_dir = _get_data_paths()
        db_file = Path(database._DB_FILE)
        db_size = db_file.stat().st_size if db_file.exists() else 0
        files_count, files_size = _walk_tree(
            share_dir / "data", skip_dirs=SKIPPED_UPLOAD_DIRS
        )
        local_count, local_size = _walk_tree(local_dir)
        try:
            free_space = shutil.disk_usage(core_settings.data_root).free
        except OSError:
            free_space = 0
        return {
            "storage_method": getattr(settings, "file_storage", "local"),
            "storage_path": storage_path,
            "db_size": db_size,
            "files_count": files_count,
            "files_size": files_size,
            "local_share_count": local_count,
            "local_share_size": local_size,
            "total_size": db_size + files_size + local_size,
            "free_space": free_space,
        }

    return await asyncio.to_thread(_collect)


def _sqlite_snapshot(source_path: Path, target_path: Path) -> None:
    source = sqlite3.connect(str(source_path), timeout=30)
    target = sqlite3.connect(str(target_path))
    try:
        source.backup(target)
    finally:
        target.close()
        source.close()


def _add_tree_to_zip(
    zf: zipfile.ZipFile, source_dir: Path, archive_prefix: str, skip_dirs: set[str] | None = None
) -> tuple[int, int]:
    count = 0
    total = 0
    if not source_dir.exists():
        return count, total
    for current_root, dirs, names in os.walk(source_dir):
        if skip_dirs:
            dirs[:] = sorted(name for name in dirs if name not in skip_dirs)
        else:
            dirs.sort()
        for name in sorted(names):
            if name.endswith(SKIPPED_UPLOAD_SUFFIXES):
                continue
            file_path = Path(current_root) / name
            if file_path.is_symlink() or not file_path.is_file():
                continue
            rel = file_path.relative_to(source_dir).as_posix()
            arcname = f"{archive_prefix}{rel}"
            try:
                zf.write(file_path, arcname)
                total += file_path.stat().st_size
                count += 1
            except OSError as exc:
                logger.warning(f"备份跳过无法读取的文件 {file_path}: {exc}")
    return count, total


def build_data_backup_archive() -> tuple[Path, str, dict]:
    """Create a data backup zip under a temp dir and return (path, filename, manifest)."""
    root, storage_path, share_dir, local_dir = _get_data_paths()
    db_file = Path(database._DB_FILE)
    if not db_file.exists():
        raise HTTPException(status_code=404, detail="数据库文件不存在，无法备份")

    root.mkdir(parents=True, exist_ok=True)
    tmp_dir = Path(tempfile.mkdtemp(prefix=".backup-", dir=str(root)))
    try:
        snapshot_path = tmp_dir / "filecodebox.db"
        _sqlite_snapshot(db_file, snapshot_path)
        db_bytes = snapshot_path.stat().st_size

        filename = data_export_filename()
        archive_path = tmp_dir / filename
        share_prefix = f"{storage_path}/share/" if storage_path else "share/"

        files_count = 0
        files_bytes = 0
        local_count = 0
        local_bytes = 0

        with zipfile.ZipFile(
            archive_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=1
        ) as zf:
            zf.write(snapshot_path, "filecodebox.db")
            # Always emit directory entries so restore can distinguish an empty
            # backed-up tree from a missing one.
            zf.writestr(share_prefix, b"")
            zf.writestr("local/", b"")
            files_count, files_bytes = _add_tree_to_zip(
                zf, share_dir, share_prefix, skip_dirs=SKIPPED_UPLOAD_DIRS
            )
            local_count, local_bytes = _add_tree_to_zip(zf, local_dir, "local/")

            manifest = {
                "app": BACKUP_APP,
                "type": BACKUP_TYPE_DATA,
                "version": APP_VERSION,
                "exported_at": _now_utc8().isoformat(timespec="seconds"),
                "storage_method": getattr(settings, "file_storage", "local"),
                "storage_path": storage_path,
                "db_bytes": db_bytes,
                "files_count": files_count,
                "files_bytes": files_bytes,
                "local_share_count": local_count,
                "local_share_bytes": local_bytes,
            }
            zf.writestr(
                "manifest.json",
                json.dumps(manifest, ensure_ascii=False, indent=2),
            )
        return archive_path, filename, manifest
    except Exception:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        raise


def _is_safe_zip_name(name: str) -> bool:
    if not name or name.startswith("/") or "\\" in name or "\x00" in name:
        return False
    trimmed = name.rstrip("/")
    if not trimmed:
        return False
    parts = trimmed.split("/")
    if any(part in ("", ".", "..") for part in parts):
        return False
    if ":" in parts[0]:
        return False
    return True


def _validate_sqlite_backup(db_path: Path) -> None:
    try:
        conn = sqlite3.connect(str(db_path))
    except sqlite3.DatabaseError as exc:
        raise HTTPException(status_code=400, detail="备份的数据库文件已损坏") from exc
    try:
        try:
            row = conn.execute("PRAGMA integrity_check").fetchone()
        except sqlite3.DatabaseError as exc:
            raise HTTPException(status_code=400, detail="备份的数据库文件已损坏") from exc
        if not row or str(row[0]).lower() != "ok":
            raise HTTPException(status_code=400, detail="备份数据库完整性校验失败")
        tables = {
            str(table[0])
            for table in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
        if "filecodes" not in tables or "keyvalue" not in tables:
            raise HTTPException(
                status_code=400, detail="备份的数据库不是有效的 FileCodeBox 数据库"
            )
    finally:
        conn.close()


def extract_and_validate_data_backup(file_obj: BinaryIO, data_root: str) -> tuple[Path, dict]:
    """Validate archive paths/db and extract it to a temp dir under data_root."""
    tmp_dir = Path(tempfile.mkdtemp(prefix=".restore-", dir=str(data_root)))
    try:
        try:
            file_obj.seek(0)
            zf = zipfile.ZipFile(file_obj)
        except (zipfile.BadZipFile, OSError, AttributeError) as exc:
            raise HTTPException(status_code=400, detail="上传的文件不是有效的 zip 备份包") from exc

        with zf:
            infos = zf.infolist()
            if not infos:
                raise HTTPException(status_code=400, detail="备份包为空")
            if len(infos) > MAX_ZIP_ENTRIES:
                raise HTTPException(status_code=400, detail="备份包文件数量过多")
            by_name = {info.filename: info for info in infos}
            manifest_info = by_name.get("manifest.json")
            if manifest_info is None:
                raise HTTPException(status_code=400, detail="备份包缺少 manifest.json")
            try:
                manifest = json.loads(zf.read(manifest_info).decode("utf-8"))
            except (ValueError, UnicodeDecodeError) as exc:
                raise HTTPException(status_code=400, detail="备份包 manifest 已损坏") from exc
            if (
                not isinstance(manifest, dict)
                or manifest.get("type") != BACKUP_TYPE_DATA
                or manifest.get("app") != BACKUP_APP
            ):
                raise HTTPException(status_code=400, detail="不是有效的 FileCodeBox 数据备份包")
            try:
                storage_path = _normalize_storage_path(manifest.get("storage_path", ""))
            except ValueError as exc:
                raise HTTPException(status_code=400, detail="备份包存储路径不合法") from exc

            share_prefix = f"{storage_path}/share/" if storage_path else "share/"
            if "filecodebox.db" not in by_name:
                raise HTTPException(status_code=400, detail="备份包缺少数据库文件")

            total_uncompressed = 0
            for info in infos:
                name = info.filename
                if info.flag_bits & 0x1:
                    raise HTTPException(status_code=400, detail="不支持加密的备份包")
                if not _is_safe_zip_name(name):
                    raise HTTPException(status_code=400, detail="备份包包含非法路径")
                allowed = (
                    name in {"manifest.json", "filecodebox.db"}
                    or name.startswith(share_prefix)
                    or name.startswith("local/")
                )
                if not allowed:
                    raise HTTPException(
                        status_code=400, detail=f"备份包包含不支持的文件: {name}"
                    )
                total_uncompressed += info.file_size

            try:
                free_space = shutil.disk_usage(data_root).free
            except OSError:
                free_space = 0
            if free_space and total_uncompressed > free_space:
                raise HTTPException(status_code=400, detail="磁盘剩余空间不足，无法恢复数据")

            root_resolved = tmp_dir.resolve()
            for info in infos:
                name = info.filename
                target = (tmp_dir / name).resolve()
                try:
                    target.relative_to(root_resolved)
                except ValueError as exc:
                    raise HTTPException(status_code=400, detail="备份包包含非法路径") from exc
                if name.endswith("/") or info.is_dir():
                    target.mkdir(parents=True, exist_ok=True)
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                with zf.open(info) as source, open(target, "wb") as destination:
                    shutil.copyfileobj(source, destination, length=1024 * 1024)

        extracted_db = tmp_dir / "filecodebox.db"
        if not extracted_db.is_file():
            raise HTTPException(status_code=400, detail="备份包缺少数据库文件")
        _validate_sqlite_backup(extracted_db)
        manifest = {**manifest, "storage_path": storage_path}
        return tmp_dir, manifest
    except Exception:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        raise


def _remove_sqlite_sidecars(db_file: Path) -> None:
    for suffix in ("-wal", "-shm"):
        sidecar = db_file.with_name(db_file.name + suffix)
        try:
            if sidecar.exists():
                sidecar.unlink()
        except OSError:
            pass


async def _reopen_database() -> None:
    await Tortoise.init(config=database.get_db_config())
    await database.init_db()


async def restore_data_archive(file_obj: BinaryIO, file_size: int = 0) -> dict:
    """Replace the live database, upload files and local share dir from a backup zip."""
    async with _restore_lock:
        root, _, _, _ = _get_data_paths()
        root.mkdir(parents=True, exist_ok=True)
        tmp_dir, manifest = await asyncio.to_thread(
            extract_and_validate_data_backup, file_obj, str(root)
        )
        storage_path = manifest["storage_path"]
        extracted_share = (
            tmp_dir / storage_path / "share" if storage_path else tmp_dir / "share"
        )
        extracted_local = tmp_dir / "local"
        extracted_db = tmp_dir / "filecodebox.db"
        share_dir = root / storage_path / "share" if storage_path else root / "share"
        local_dir = root / "local"
        db_file = Path(database._DB_FILE)
        old_dir = root / f".restore-old-{uuid.uuid4().hex}"
        old_dir.mkdir(parents=True, exist_ok=True)
        old_db_snapshot = old_dir / "filecodebox.db"

        share_moved = False
        local_moved = False
        share_installed = False
        local_installed = False
        db_touched = False

        try:
            # 1) Consistent rollback snapshot of the current database before touching anything.
            if db_file.exists():
                await asyncio.to_thread(_sqlite_snapshot, db_file, old_db_snapshot)

            # 2) Move current file trees aside, install backup trees.
            if share_dir.exists():
                await asyncio.to_thread(os.replace, share_dir, old_dir / "share")
                share_moved = True
            if local_dir.exists():
                await asyncio.to_thread(os.replace, local_dir, old_dir / "local")
                local_moved = True

            share_dir.parent.mkdir(parents=True, exist_ok=True)
            if extracted_share.exists():
                await asyncio.to_thread(os.replace, extracted_share, share_dir)
                share_installed = True
            else:
                share_dir.mkdir(parents=True, exist_ok=True)
            if extracted_local.exists():
                await asyncio.to_thread(os.replace, extracted_local, local_dir)
                local_installed = True
            else:
                local_dir.mkdir(parents=True, exist_ok=True)

            # 3) Swap the database file with Tortoise connections closed.
            db_touched = True
            await Tortoise.close_connections()
            await asyncio.to_thread(os.replace, extracted_db, db_file)
            _remove_sqlite_sidecars(db_file)
            await _reopen_database()
            await refresh_settings(force=True)
        except Exception as exc:
            logger.error(f"数据恢复失败，开始回滚: {exc}", exc_info=True)
            await _rollback_restore(
                db_file=db_file,
                old_db_snapshot=old_db_snapshot,
                db_touched=db_touched,
                share_dir=share_dir,
                local_dir=local_dir,
                old_dir=old_dir,
                share_moved=share_moved,
                local_moved=local_moved,
                share_installed=share_installed,
                local_installed=local_installed,
            )
            if isinstance(exc, HTTPException):
                raise
            raise HTTPException(
                status_code=500, detail=f"数据恢复失败，已回滚到恢复前状态: {exc}"
            ) from exc
        finally:
            await asyncio.to_thread(shutil.rmtree, old_dir, True)
            await asyncio.to_thread(shutil.rmtree, tmp_dir, True)

        try:
            await refresh_settings(force=True)
        except Exception:
            pass
        return {
            "storage_path": storage_path,
            "files_count": manifest.get("files_count", 0),
            "files_bytes": manifest.get("files_bytes", 0),
            "local_share_count": manifest.get("local_share_count", 0),
            "exported_at": manifest.get("exported_at"),
            "upload_size": file_size,
        }


async def _rollback_restore(
    *,
    db_file: Path,
    old_db_snapshot: Path,
    db_touched: bool,
    share_dir: Path,
    local_dir: Path,
    old_dir: Path,
    share_moved: bool,
    local_moved: bool,
    share_installed: bool,
    local_installed: bool,
) -> None:
    try:
        if db_touched and old_db_snapshot.exists():
            try:
                await Tortoise.close_connections()
            except Exception:
                pass
            await asyncio.to_thread(shutil.copy2, old_db_snapshot, db_file)
            _remove_sqlite_sidecars(db_file)
            try:
                await _reopen_database()
                await refresh_settings(force=True)
            except Exception:
                logger.error("回滚后重建数据库连接失败", exc_info=True)
        for moved, installed, current, backup in (
            (share_moved, share_installed, share_dir, old_dir / "share"),
            (local_moved, local_installed, local_dir, old_dir / "local"),
        ):
            try:
                if installed and current.exists():
                    await asyncio.to_thread(shutil.rmtree, current, True)
                if moved and backup.exists():
                    await asyncio.to_thread(os.replace, backup, current)
            except Exception:
                logger.error(f"回滚文件目录失败: {current}", exc_info=True)
    except Exception:
        logger.error("回滚恢复数据时发生异常", exc_info=True)
