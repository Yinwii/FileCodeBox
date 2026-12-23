#!/bin/sh
# BW25 部署同步脚本：从 GitHub master 拉取最新提交，有变更时重新构建并启动 FileCodeBox。
# 用法：sh deploy/bw25/update.sh [sync|up|status|logs]
set -eu

ROOT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
COMPOSE_FILE="$ROOT_DIR/deploy/bw25/compose.yml"
LOCK_FILE=${FCB_LOCK_FILE:-/var/lock/filecodebox-update.lock}
FCB_PORT=${FCB_PORT:-48345}
BRANCH=${FCB_BRANCH:-master}
CONTAINER=${FCB_CONTAINER:-filecodebox}

log() {
  echo "[filecodebox-update] $(date '+%F %T') $*"
}

exec 9>"$LOCK_FILE"
if ! flock -n 9; then
  log "another update is running, skip"
  exit 0
fi

build_and_start() {
  cd "$ROOT_DIR"

  # 仓库提交的 themes/2024 可能是 CCS 子路径构建（/filebox/assets/*）。
  # BW25 根路径部署需要根路径产物，否则静态资源 404，这里自动重建一次。
  if grep -q '/filebox/assets/' "$ROOT_DIR/themes/2024/index.html" 2>/dev/null; then
    log "themes/2024 is a /filebox/ subpath build, rebuilding root assets in node container"
    docker run --rm \
      -v "$ROOT_DIR:/repo" \
      -w /repo/fcb-fronted \
      node:24-alpine \
      sh -eu -c 'npm install --global pnpm@9.15.9 >/dev/null 2>&1 && pnpm install --frozen-lockfile >/dev/null && pnpm build'
  fi

  FCB_PORT="$FCB_PORT" docker compose -f "$COMPOSE_FILE" up -d --build
  log "container started on port $FCB_PORT"
}

CMD=${1:-sync}
case "$CMD" in
  sync)
    cd "$ROOT_DIR"
    git fetch --quiet origin "$BRANCH"
    LOCAL=$(git rev-parse HEAD)
    REMOTE=$(git rev-parse "origin/$BRANCH")
    RUNNING=$(docker inspect -f '{{.State.Running}}' "$CONTAINER" 2>/dev/null || true)
    if [ "$LOCAL" = "$REMOTE" ] && [ "$RUNNING" = "true" ]; then
      log "already up to date ($LOCAL)"
      exit 0
    fi
    if [ "$LOCAL" != "$REMOTE" ]; then
      log "updating $LOCAL -> $REMOTE"
      git reset --hard --quiet "$REMOTE"
    else
      log "no new commits, container not running, starting current $LOCAL"
    fi
    build_and_start
    log "deployed $REMOTE"
    ;;
  up)
    build_and_start
    ;;
  status)
    FCB_PORT="$FCB_PORT" docker compose -f "$COMPOSE_FILE" ps
    ;;
  logs)
    docker logs -f --tail=100 "$CONTAINER"
    ;;
  *)
    echo "用法: $0 [sync|up|status|logs]" >&2
    exit 2
    ;;
esac
