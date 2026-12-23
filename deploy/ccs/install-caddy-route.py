#!/usr/bin/env python3
"""Install the /filebox route into the CCS Plane Caddy autosave config."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

DEFAULT_CONFIG = Path("/var/lib/docker/volumes/plane-app_proxy_config/_data/caddy/autosave.json")
CADDY_CONTAINER = "plane-app-proxy-1"
CADDY_CONFIG = "/config/caddy/autosave.json"


def route_paths(route: dict) -> set[str]:
    paths: set[str] = set()
    for matcher in route.get("match", []):
        for path in matcher.get("path", []):
            paths.add(path)
    return paths


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--no-reload", action="store_true")
    args = parser.parse_args()

    if not args.config.exists():
        print(f"Config not found: {args.config}", file=sys.stderr)
        return 1

    with args.config.open("r", encoding="utf-8") as handle:
        config = json.load(handle)

    routes = config["apps"]["http"]["servers"]["srv0"]["routes"]
    original_count = len(routes)
    routes[:] = [
        route
        for route in routes
        if not ({"filebox", "/filebox", "/filebox/*"} & route_paths(route))
    ]

    filebox_route = {
        "match": [{"path": ["/filebox", "/filebox/*"]}],
        "handle": [
            {"handler": "rewrite", "strip_path_prefix": "/filebox"},
            {
                "handler": "reverse_proxy",
                "upstreams": [{"dial": "filecodebox:12345"}],
            },
        ],
    }

    # Plane 的全局请求体限制是 5MB。FileCodeBox 默认允许 10MB，
    # 因此把专用路由放在最前面，并设置 128MB 的代理上限；后端仍按站点配置执行最终限制。
    filebox_route["handle"].insert(0, {"handler": "request_body", "max_size": 134217728})
    routes.insert(0, filebox_route)

    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = args.config.with_name(f"autosave.json.bak-{stamp}")
    shutil.copy2(args.config, backup)

    temp = args.config.with_name(f"autosave.json.tmp-{os.getpid()}")
    with temp.open("w", encoding="utf-8") as handle:
        json.dump(config, handle, ensure_ascii=False, separators=(",", ":"))
        handle.write("\n")
    os.replace(temp, args.config)

    print(f"Backup: {backup}")
    print(f"Routes: {original_count} -> {len(routes)}; inserted /filebox before global body limiter")

    if not args.no_reload:
        subprocess.run(
            [
                "docker",
                "exec",
                CADDY_CONTAINER,
                "caddy",
                "reload",
                "--config",
                CADDY_CONFIG,
                "--adapter",
                "json",
            ],
            check=True,
        )
        print("Caddy reloaded")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
