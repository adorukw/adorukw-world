# AdoruWorld

AdoruWorld 是一个个人站点，用来写文章、整理图鉴、浏览笔记和项目。文章、图鉴和媒体由 FastAPI 与 SQLite 管理，笔记和项目来自 GitHub。长期目标是把这些内容整理成可供检索的个人知识库。

## 本地启动

在仓库根目录打开两个终端。后端使用 uv，前端使用 nvm 和 npm。

```bash
# 终端一
cd server
uv sync --locked
uv run --locked python -m scripts.run
```

```bash
# 终端二
cd client
nvm use
npm ci
npm run dev
```

第一次使用时如缺少指定的 Node.js 版本，在 `client/` 执行 `nvm install`。日常启动可跳过依赖安装。打开[开发首页](http://127.0.0.1:5173/adoru-world/)或[接口文档](http://127.0.0.1:8000/docs)。

在 Server 上使用系统 Nginx 时，按[手动部署指南](docs/8_系统架构与部署.md#6-用-nginx-运行个人博客)发布。Aurorax 通过[单端口 SSH 转发](docs/12_通过SSH跳板访问博客.md)访问三个应用。

首次启动自动创建空的 SQLite 内容库，后续启动自动迁移。希望在独立目录试运行时，请先按[后端指南](docs/2_后端uv启动.md)指定临时数据库和上传目录。管理页和内容写入需要管理员登录。首次启动后从项目根目录运行 `cat server/instance/setup-code`，打开「管理」创建首位管理员。

## 开发与部署

- [从空库开始写文章、记录图鉴和管理站点](docs/10_内容管理与图鉴记录.md)
- [站点数据导入、导出与清空](docs/11_站点数据导入导出与清空.md)
- [管理员登录、权限分配与密码恢复](docs/9_管理员登录与用户权限.md)
- [系统架构、API v2、备份恢复与部署](docs/8_系统架构与部署.md)
- [使用 uv 启动后端](docs/2_后端uv启动.md)和[使用 nvm 启动前端及配置 SSH 转发](docs/3_前端启动.md)
- [火红视觉风格参考](docs/4_视觉风格参考.html)可在克隆后用浏览器打开
- [笔记目录与限流处理](docs/5_笔记目录与限流处理.md)、[文章列表与图鉴归档](docs/6_文章列表与图鉴归档.md)、[设置与城镇背景](docs/7_设置页面与城镇背景.md)

本地检查命令见[开发入口](docs/8_系统架构与部署.md#1-开发入口)。
