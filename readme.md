<div align="center">

<img src="./docs/public/logo_small.png" alt="FileCodeBox" width="96" />

# FileCodeBox

### 像取快递一样取文件

一个轻量、现代的自托管文件分享工具。无需注册，上传后获得口令，对方输入即可取件。

[在线演示](https://share.lanol.cn)　·　[使用文档](https://fcb-docs.aiuo.net/)　·　[English](./readme_en.md)

[![Release](https://img.shields.io/github/v/release/vastsa/FileCodeBox?style=flat-square&color=111111)](https://github.com/vastsa/FileCodeBox/releases/latest)
[![Docker Pulls](https://img.shields.io/docker/pulls/lanol/filecodebox?style=flat-square&logo=docker&color=111111)](https://hub.docker.com/r/lanol/filecodebox)
[![Stars](https://img.shields.io/github/stars/vastsa/FileCodeBox?style=flat-square&logo=github&color=111111)](https://github.com/vastsa/FileCodeBox/stargazers)
[![License](https://img.shields.io/github/license/vastsa/FileCodeBox?style=flat-square&color=111111)](./LICENSE)

<br />

<img src="./.github/images/readme/banner_zh.webp" alt="FileCodeBox" width="100%" />

</div>

## 一条命令开始

```bash
docker run -d --restart unless-stopped \
  -p 12345:12345 \
  -v ./data:/app/data \
  -e APP_ENV=production \
  -e LOG_LEVEL=warning \
  --log-opt max-size=10m \
  --log-opt max-file=3 \
  --name filecodebox \
  lanol/filecodebox:2.9.4 # x-release-please-version
```

访问 `http://localhost:12345`，完成首次初始化。生产环境建议固定版本号；`latest` 指向最新正式版。
## AI 客户端与 MCP

FileCodeBox 支持 **MCP Streamable HTTP**，可从兼容的 AI 客户端创建文本和文件分享。服务端点为 `http://<你的服务器地址>:12345/mcp`（本机部署可用 `http://localhost:12345/mcp`），默认无需 Token。工具包括 `share_text` 和 `share_file`。若关闭游客上传或启用 MCP Token 校验，客户端需配置 `Authorization: Bearer <管理员 Token>`。

详见 [MCP 接入指南](https://fcb-docs.aiuo.net/guide/mcp)。

## 简单，但足够强大

<table>
<tr>
<td width="33%" valign="top"><b>即传即取</b><br /><sub>文件与文本统一分享，支持拖拽、粘贴、批量与分片上传。</sub></td>
<td width="33%" valign="top"><b>按需失效</b><br /><sub>按时间、取件次数或永久保存，自动清理过期内容。</sub></td>
<td width="33%" valign="top"><b>数据自主</b><br /><sub>本地、S3、OneDrive、WebDAV 与 OpenDAL，数据留在自己的基础设施。</sub></td>
</tr>
</table>

## 从分享，到管理

<table>
<tr>
<td width="50%"><img src="./.github/images/readme/send.webp" alt="文件发送页面" /></td>
<td width="50%"><img src="./.github/images/readme/dashboard.webp" alt="管理仪表盘" /></td>
</tr>
</table>

<table>
<tr>
<td width="33%"><img src="./.github/images/readme/login.webp" alt="管理登录" /></td>
<td width="33%"><img src="./.github/images/readme/files.webp" alt="文件管理" /></td>
<td width="33%"><img src="./.github/images/readme/settings.webp" alt="系统设置" /></td>
</tr>
</table>

`FastAPI`　`Vue 3`　`SQLite`　`Docker`　`S3`　`WebDAV`　`Dark Mode`　`双主题皮肤`

</div>

## 本 Fork 定制说明

基于上游 [vastsa/FileCodeBox](https://github.com/vastsa/FileCodeBox) 2.9.4，复刻 [文件快递柜](https://wjkdg.com/) 的前端风格，保留上游默认主题，新增「文件快递柜」皮肤，并提供后台统一设置默认主题的能力。

### 双主题与默认外观

| 功能 | 说明 |
|---|---|
| **默认主题** | 上游简洁现代风格 |
| **文件快递柜** | 按 [文件快递柜](https://wjkdg.com/) 完整复刻的前台视图：页头品牌与贴纸、大标题高亮、卡片内寄件/取件分段导航、文件/文字分段与拖拽上传区、取件码格与查询/重置、高强度加密与阅后即焚勾选项、内联寄件成功结果（彩色取件码格可点击复制、取件链接、二维码与复制按钮）、内联取件结果（文件信息条、文件行与下载/一键下载、文字内容与复制、加密内容浏览器端解密）、三色特色卡与页脚；深色模式同步适配 |
| **明暗模式** | 浅色 / 深色 / 跟随系统，两套皮肤均支持 |
| **前台 / 后台切换** | 前台右上角与后台顶栏均提供主题切换按钮，共用同一份 `localStorage` 设置 |
| **后台默认外观** | 系统设置 → 基本设置 → 默认外观：可设置「默认皮肤」「默认明暗模式」「强制覆盖访客本地选择」 |
| **界面主题下拉** | 上游主题目录选择器（`themes_select`），请保持 `2024`；切换为 `2023` 会回到上游老版前端，双皮肤与后台改动均不可用 |

- 「强制覆盖访客本地选择」关闭时：访客可自行切换主题；后台的「默认皮肤」「默认明暗模式」发生变更后，会通过本地 `themeDefaultStamp` 标记自动覆盖访客浏览器里缓存的旧皮肤（无需强制开关即可生效，保存后当前页面也会立即应用）。开启后：每次打开页面都会重置为后台默认主题。
- 对应后端配置项：`default_theme_skin`（`default` / `clone`）、`default_theme_mode`（`light` / `dark` / `system`）、`force_default_theme`（`0` / `1`），经 `/api/v1/config` 下发，并由 `index.html` 的内联脚本在首屏预应用，避免主题闪烁。
- 复刻视图与默认视图共用上述同一套主题状态与后台默认设置，不另起开关；取件码长度沿用本项目的 5 位规则，上传/取件/下载/复制/有效期/记录等后端能力全部复用原有 composable。
- **高强度加密**：勾选后在浏览器端用 AES-GCM（`@noble/ciphers`，HTTP 环境也可用）加密文件/文字，密钥只写入取件链接的 `key` 参数并缓存在本机；服务器只存密文，取件时在浏览器端解密下载/显示，只凭取件码或非完整链接无法解密。
- **阅后即焚**：勾选后自动使用后端次数型有效期（`expire_style=count`、`expire_value=1`），文字首次取件即销毁、文件首次下载即销毁，再次查询返回文件已过期。

### 后台体验修复

- 文件管理「所有文件」列表：名称列单行显示文件名与状态徽章（移除重复的扩展名行与多行提示）；取件码列改为点击即复制按钮（带复制图标与 1.6 秒成功态），详情弹窗仍保留复制按钮。
- 管理端顶栏补齐主题切换控件，与前台保持一致的皮肤 / 明暗切换体验。
- 寄件/取件切换抖动修复：`/` 与 `/send` 共用 `TransferView.vue` 外壳与稳定路由 key，路由过渡统一为 `out-in` 并移除离场位移与绝对定位，切页不再双屏重叠或整页重挂载。
- 取件面板版式放大：增加标题说明、取件小贴士卡与最小高度，放大 OTP 取件码格、查询按钮与间距，与寄件面板观感均衡；页脚显式使用页面背景色 `var(--clone-bg)`，与页面背景保持一致。
- 提示条（Toast）改为单行居中紧凑布局（图标 28px、上下内边距 10px、总高约 52px），文字下方不再出现看似空行的留白，底部细进度条保留。
- 文件编辑弹窗：「过期时间」旁新增「永不过期」开关，点选切换后清空 `expired_at`（后端 `/admin/file/update` 新增 `clear_expired_at`）；「下载次数限制」输入框始终显示实际存储值（如 `-1`），标题旁「不限次数」开关可点选切换，开启写入 `-1`、关闭恢复为有限次数且不影响过期时间。批量编辑的取件次数模式同样支持。开关样式由后台「系统设置 → 默认外观 → 编辑弹窗开关样式」全局控制：可选胶囊按钮（默认，有底色表示已启用）或复选框，保存后立即生效。
- 下拉框统一重绘：新增 `ModernSelect.vue` 现代弹窗式下拉组件（Teleport 浮层、圆角阴影、选中勾选、键盘导航与 ARIA、亮暗主题适配），替换系统设置、文件管理筛选、本地分享、寄件页有效期及快递柜皮肤中的全部原生 `<select>`。
- 角色单文件上限：后台「系统设置 → 上传设置」新增「游客单文件上限」「管理员单文件上限」（`guest_upload_size` / `admin_upload_size`，`0` 表示沿用全局单文件上限），普通上传、分片上传、预签名上传与 MCP 上传均按请求角色（有效管理员 Token 为管理员，否则为游客）分别校验。
- 取件码类型扩展：后台「系统设置 → 上传设置 → 取件码规则」与初始化向导新增「字母取件码」（5 位大写字母）与「小写字母取件码」（5 位小写字母），保留原有「数字取件码」（5 位数字）与「随机字符取件码」（5 位大写字母+数字）；取件查询对字母类取件码支持忽略大小写匹配。
- 参数配置备份与恢复：后台「系统设置」底部新增「参数配置备份与恢复」，支持一键导出 JSON 配置备份（含设置项与管理密码哈希，不含 `jwt_secret`）与从备份文件导入恢复；导入会校验配置合法性、忽略程序内置主题列表，管理员密码变化时自动提示重新登录。
- 文件数据备份与恢复：后台新增「文件数据备份与恢复」，通过 SQLite 在线备份接口生成一致性数据库快照，并将本地上传文件（跳过未完成分片）与 `data/local` 本地分享引用一起打包为 zip；恢复时校验 zip 路径安全、清单与数据库完整性后替换数据库与文件目录并自动重连数据库，失败则回滚。支持接口：`GET /admin/config/export`、`POST /admin/config/import`、`GET /admin/data/stats`、`GET /admin/data/export`、`POST /admin/data/import`。S3/WebDAV 等外部存储上的文件不包含在数据备份中。
- 有效期与最长保存时间扩展：上传页「过期方式」新增「按周」「按月」「按年」「自定义时长」（支持 `3天`、`2周`、`6个月`、`1.5天`、`1天12小时` 等写法，月按 30 天、年按 365 天计），保留原有「按分钟」「按小时」「按天数」「按下载次数」「永久有效」；上传页（默认皮肤与复刻皮肤）的过期方式下拉统一使用现代弹层样式，选择「自定义」时同时提供「数量 + 周期（秒/分钟/小时/天/周/月/年）」组合选择与手输输入框，组合修改会同步到手输文本、手输可解析时也会回填组合；上传页默认有效期改为「永久有效」（站点未开放永久有效时回退到第一种可用方式）。后台「文件最长保存时间」单位新增「周」「月」「年」「自定义」「永久」，其中「永久」对应 `max_save_seconds=0` 表示不限制（不再把 0 当作 7 天兜底），自定义支持同样的时长写法；初始化向导默认也改为「永久（不限制）」，并新增 `expire_style` 合法值校验。
- 文件列表表格压缩优化：表头禁止换行（「选择」等单行显示）、单元格内边距统一收紧、操作列改为带 `title`/`aria-label` 的紧凑图标按钮、名称截断上限收窄、徽章内联显示不占额外行高，桌面端取消横向滚动条。

### 多语言界面

- 右上角语言按钮可在 `中文` / `English` 之间切换，选择写入 `localStorage` 并同步 `document.documentElement.lang`，刷新后保持。
- 文件快递柜复刻页（页头、贴士、寄件/取件面板、加密与阅后即焚选项、寄件/取件结果、提示与页脚）、主题设置菜单、登录页、记录详情弹窗、分页、后台「默认外观」以及上传/复制/配置/登录/统计时长等反馈消息均已接入 `vue-i18n`，英文切换后整页生效。
- 语言包位于 `fcb-fronted/src/i18n/locales/zh-CN.ts` 与 `en-US.ts`，两套键保持对齐；有效期单位在英文下区分单复数（`1 day` / `3 days`、`1 time` / `5 times`），取件信息与到期时间按当前语言格式化。
- 后台站点名称、公告等由管理端配置的内容属于运营文案，不随界面语言自动翻译。

### 部署方式与一键脚本

| 方式 | 适用场景 | 说明 |
|---|---|---|
| **本地 Fork 一键脚本（推荐）** | Windows / Linux / macOS / Git Bash | 根目录 `deploy.bat`（Windows）或 `sh deploy.sh`（Linux/macOS/Git Bash），使用 `deploy/docker-compose.local.yml` 本地构建镜像并启动，包含双主题与后台改动 |
| **Docker Compose（官方镜像）** | 快速体验上游原版 | 根目录 `docker-compose.yml` 或 `deploy.sh up-published`，使用 `lanol/filecodebox:2.9.4`，不含本 Fork 改动 |
| **Docker Run** | 单容器临时运行 | `docker run -d --name filecodebox -p 12345:12345 -v fcb-data:/app/data lanol/filecodebox:latest` |
| **手动 Python 运行** | 本机调试 / 无 Docker 环境 | `pip install -r requirements.txt` 后执行 `python main.py` |
| **GitHub Actions 镜像** | 发布多架构镜像 | `.github/workflows/docker-image.yml` 在推送分支/标签时构建 `linux/amd64,linux/arm64` 镜像并推送到 Docker Hub |
| **CCS 生产部署** | 当前线上 `http://192.3.179.10/filebox/` | `sh scripts/build-frontend.sh ccs` 构建前端后，按 `deploy/ccs/README.md` 同步并用 `deploy/ccs/compose.yml` 启动，反向代理由现有 Caddy 负责，不在一键脚本内改动 |
| **BW25 生产部署** | 线上 `http://152.53.86.5:48345/` | 按 `deploy/bw25/README.md` 从 GitHub 克隆后用 `deploy/bw25/compose.yml` 构建启动；`deploy/bw25/update.sh` + cron 每 5 分钟同步 GitHub `master` 并有变更时自动重建部署 |

一键脚本常用命令（Windows 将 `sh deploy.sh` 换成 `deploy.bat`）：

```bash
sh deploy.sh                 # 等价于 sh deploy.sh up：构建本地 Fork 镜像并启动
FCB_PORT=8080 sh deploy.sh up # 指定对外端口
sh deploy.sh up-published    # 使用上游官方镜像启动（不含 Fork 改动）
sh deploy.sh logs            # 查看日志
sh deploy.sh status          # 查看容器状态
sh deploy.sh restart         # 重启
sh deploy.sh down            # 停止并删除容器（数据卷 fcb-data 保留）
```

可用环境变量：`FCB_PORT`（默认 `12345`）、`FCB_IMAGE`（默认 `filecodebox-fork:local`）、`FCB_LOG_LEVEL`（默认 `warning`）。脚本会先检查 Docker 与 Docker Compose 是否可用；构建本地镜像需要能够访问 GitHub（`Dockerfile` 会拉取 2023 主题依赖）。

### 源码与构建

- 2024 前端源码收纳在 `fcb-fronted/`，使用锁定版本的 `pnpm@9.15.9` 构建。
- 构建产物随仓库提交在 `themes/2024`，Docker 构建不再临时拉取前端仓库，Fork 可独立复现；`themes/2023` 仍由 `Dockerfile` 从上游 `vastsa/FileCodeBoxFronted2023` 构建。

```bash
# 根路径部署
sh scripts/build-frontend.sh root

# CCS /filebox/ 子路径部署
sh scripts/build-frontend.sh ccs
```

### BW25 部署与自动同步

- 线上前台：`http://152.53.86.5:48345/`；后台：`http://152.53.86.5:48345/#/admin`。
- 仓库提交的 `themes/2024` 为根路径构建产物（`sh scripts/build-frontend.sh root`）；CCS 子路径部署前需在本地重新执行 `sh scripts/build-frontend.sh ccs` 后同步。
- BW25 部署目录 `/root/data/docker/FileCodeBox`，数据卷 `filecodebox-data`；脚本说明与验证命令见 [`deploy/bw25/README.md`](./deploy/bw25/README.md)。
- 更新流程：本地提交并 `git push origin master` 后，BW25 的 cron 任务会运行 `deploy/bw25/update.sh` 拉取 GitHub `master` 并自动重建重启；也可手动立即执行同一脚本。

### CCS 部署与账号说明

- 线上前台：`http://192.3.179.10/filebox/`；后台：`http://192.3.179.10/filebox/#/admin`（服务器 `192.3.179.10:24022`，经 BW25 跳板）。
- 部署脚本与代理配置见 [`deploy/ccs/README.md`](./deploy/ccs/README.md)。
- 本项目沿用上游**单管理员、游客匿名使用**的设计：无用户注册/登录和多用户配额，所有游客共用「总存储容量上限」与上传限流；管理员密码在系统设置 → 基本设置 → 管理员密码中修改。

## 继续了解

- [快速开始](https://fcb-docs.aiuo.net/guide/getting-started) · 部署、初始化与升级
- [存储配置](https://fcb-docs.aiuo.net/guide/storage) · 本地与对象存储
- [安全设置](https://fcb-docs.aiuo.net/guide/security) · 限流、会话与访问保护
- [API 文档](https://fcb-docs.aiuo.net/api/) · 上传、取件与管理接口
- [前端源码](./fcb-fronted) · 当前 2024 主题（已包含双皮肤改动）

## 参与项目

欢迎 [提交 Issue](https://github.com/vastsa/FileCodeBox/issues/new/choose) 或 Pull Request。项目基于 [LGPL-3.0](./LICENSE) 发布。

## 免责声明

本项目仅供合法的文件与文本分享场景使用。请勿上传、存储或传播违法、侵权或未经授权的内容；使用者应自行承担部署、数据合规与内容管理责任。

<div align="center">

**如果 FileCodeBox 对你有帮助，欢迎点亮一个 Star。**

</div>
