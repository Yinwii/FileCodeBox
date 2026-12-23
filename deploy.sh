#!/bin/sh
set -eu

ROOT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
LOCAL_COMPOSE="$ROOT_DIR/deploy/docker-compose.local.yml"
PUBLISHED_COMPOSE="$ROOT_DIR/docker-compose.yml"

FCB_PORT=${FCB_PORT:-12345}
FCB_IMAGE=${FCB_IMAGE:-filecodebox-fork:local}
COMPOSE_PROJECT_NAME=${COMPOSE_PROJECT_NAME:-filecodebox}
export FCB_PORT FCB_IMAGE COMPOSE_PROJECT_NAME

usage() {
  cat <<'EOF'
用法: sh deploy.sh [命令]

命令:
  up             一键构建本地 Fork 镜像并启动（默认，包含双主题与后台改动）
  up-published   使用上游官方镜像 lanol/filecodebox:2.9.4 启动（不含本 Fork 改动）
  down           停止并删除容器（数据卷保留）
  restart        重启容器
  logs           查看并跟随日志
  status         查看容器状态
  help           显示本帮助

环境变量:
  FCB_PORT       对外端口，默认 12345
  FCB_IMAGE      本地镜像名称，默认 filecodebox-fork:local
  FCB_LOG_LEVEL  日志级别，默认 warning

示例:
  sh deploy.sh
  FCB_PORT=8080 sh deploy.sh up
EOF
}

require_docker() {
  if ! command -v docker >/dev/null 2>&1; then
    echo "未找到 docker，请先安装 Docker Engine 或 Docker Desktop。" >&2
    exit 1
  fi
  if ! docker info >/dev/null 2>&1; then
    echo "Docker 服务未启动，请先启动 Docker 后再重试。" >&2
    exit 1
  fi
  if docker compose version >/dev/null 2>&1; then
    COMPOSE="docker compose"
  elif command -v docker-compose >/dev/null 2>&1; then
    COMPOSE="docker-compose"
  else
    echo "未找到 Docker Compose，请先安装 Docker Compose。" >&2
    exit 1
  fi
}

CMD=${1:-up}
case "$CMD" in
  help|-h|--help)
    usage
    exit 0
    ;;
esac

require_docker

case "$CMD" in
  up|local)
    echo "正在构建并启动本地 Fork 镜像（包含双主题与后台改动）..."
    $COMPOSE -f "$LOCAL_COMPOSE" up -d --build
    echo "部署完成：http://localhost:${FCB_PORT}"
    echo "查看日志：sh deploy.sh logs"
    ;;
  up-published|published)
    echo "正在使用上游官方镜像启动（不含本 Fork 改动）..."
    $COMPOSE -f "$PUBLISHED_COMPOSE" up -d
    echo "部署完成：http://localhost:12345"
    ;;
  down)
    $COMPOSE -f "$LOCAL_COMPOSE" down
    ;;
  restart)
    $COMPOSE -f "$LOCAL_COMPOSE" restart
    ;;
  logs)
    $COMPOSE -f "$LOCAL_COMPOSE" logs -f --tail=100
    ;;
  status)
    $COMPOSE -f "$LOCAL_COMPOSE" ps
    ;;
  *)
    echo "未知命令：$CMD" >&2
    usage >&2
    exit 2
    ;;
esac
