#!/bin/sh
set -eu

ROOT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
FRONTEND_DIR="$ROOT_DIR/fcb-fronted"
MODE=${1:-root}

if [ ! -d "$FRONTEND_DIR/node_modules" ]; then
  echo "Installing frontend dependencies with pnpm@9.15.9..."
  corepack pnpm@9.15.9 --dir "$FRONTEND_DIR" install --frozen-lockfile
fi

case "$MODE" in
  root)
    unset VITE_BASE_PATH VITE_API_BASE_URL_PROD
    ;;
  ccs)
    # 不以 / 开头，避免 Git Bash/MSYS 将值转换成本机 PortableGit 路径。
    # Vite 与 API 客户端会分别补齐导出的 /filebox/ 和 /filebox。
    export VITE_BASE_PATH=filebox/
    export VITE_API_BASE_URL_PROD=filebox
    ;;
  *)
    echo "Usage: $0 [root|ccs]" >&2
    exit 2
    ;;
esac

corepack pnpm@9.15.9 --dir "$FRONTEND_DIR" build
