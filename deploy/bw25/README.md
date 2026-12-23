# BW25 部署

BW25 对应 `152.53.86.5`（SSH 端口 `25022`）。服务器 80/443 由 poste.io 邮件容器占用，FileCodeBox 直接映射独立端口，根路径访问，不依赖反向代理。

- 部署目录：`/root/data/docker/FileCodeBox`（从 GitHub 克隆）
- 对外地址：`http://152.53.86.5:48345/`（可用 `FCB_PORT` 覆盖）
- 后台地址：`http://152.53.86.5:48345/#/admin`
- 数据卷：`filecodebox-data` → 容器内 `/app/data`（SQLite 与已上传文件）

## 首次部署

仓库提交的 `themes/2024` 为根路径构建产物（供 BW25 直接使用）；CCS 部署前仍需在本地执行 `sh scripts/build-frontend.sh ccs` 生成子路径产物再同步。若 BW25 拉到的是子路径产物，`update.sh` 会自动在 `node:24-alpine` 容器中重建根路径产物。

在 BW25 上执行：

```bash
git clone https://github.com/Yinwii/FileCodeBox.git /root/data/docker/FileCodeBox
cd /root/data/docker/FileCodeBox
sh deploy/bw25/update.sh up
```

首次访问 `http://152.53.86.5:48345/` 完成初始化，并在后台修改管理员密码。

## 自动同步 GitHub

在 BW25 的 root crontab 中每 5 分钟检查一次 `origin/master`，有新的提交就自动重置、重建并重启：

```cron
*/5 * * * * /bin/sh /root/data/docker/FileCodeBox/deploy/bw25/update.sh >> /var/log/filecodebox-update.log 2>&1
```

手动立即更新：

```bash
ssh bw25 "/bin/sh /root/data/docker/FileCodeBox/deploy/bw25/update.sh"
```

查看日志与状态：

```bash
ssh bw25 "tail -n 50 /var/log/filecodebox-update.log"
ssh bw25 "docker logs --tail 100 filecodebox"
ssh bw25 "sh /root/data/docker/FileCodeBox/deploy/bw25/update.sh status"
```

## 验证

```bash
curl -I http://152.53.86.5:48345/
docker inspect -f '{{.State.Status}} {{json .State.Health}}' filecodebox 2>/dev/null || docker ps --filter name=filecodebox
```

## 数据备份与回滚

数据保存在 Docker 卷 `filecodebox-data` 中，重新构建镜像不会丢失；回滚代码只需在仓库目录执行 `git reset --hard <commit>` 后执行 `sh deploy/bw25/update.sh up`。
