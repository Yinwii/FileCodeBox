# CCS 部署

CCS 对应车队清单中的 `ColoCrossing`（`192.3.179.10:24022`），通过 BW25 跳板连接。服务器 80 端口由 Plane 的 Caddy 占用，因此 FileCodeBox 不直接映射公网端口，而是接入 `plane-app_default` 网络，由 Caddy 转发 `/filebox/*`。

## 构建

在仓库根目录执行：

```bash
sh scripts/build-frontend.sh ccs
```

产物输出到 `themes/2024`，资源前缀为 `/filebox/`，API base 为 `/filebox`。

## 部署

将仓库同步到 CCS，例如 `/root/data/docker/FileCodeBox`，然后执行：

```bash
cd /root/data/docker/FileCodeBox
docker compose -f deploy/ccs/compose.yml up -d --build
python3 deploy/ccs/install-caddy-route.py
```

首次访问 `http://192.3.179.10/filebox/` 完成初始化。

> `/filebox` 专用 Caddy 路由通过 `request_body max_size = 1 TiB` 覆盖 Plane 全局 5MB 请求体限制，代理层不设置实际上传上限（与 BW25 直连部署一致）；上传与数据恢复大小由 FileCodeBox 站点配置及磁盘空间决定。

## 验证

```bash
curl -I http://192.3.179.10/filebox/
docker logs --tail 100 filecodebox
docker exec plane-app-proxy-1 caddy validate --config /config/caddy/autosave.json
```

## 回滚

Caddy 安装脚本会在配置同目录生成 `autosave.json.bak-<时间戳>`。需要回滚时停止 FileCodeBox、恢复备份并重新加载 Caddy：

```bash
docker compose -f deploy/ccs/compose.yml down
cp /var/lib/docker/volumes/plane-app_proxy_config/_data/caddy/autosave.json.bak-<时间戳> \
   /var/lib/docker/volumes/plane-app_proxy_config/_data/caddy/autosave.json
docker exec plane-app-proxy-1 caddy reload --config /config/caddy/autosave.json
```
