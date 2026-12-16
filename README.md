# AdoruWorld

AdoruWorld 是一个个人站点，用来写文章、整理图鉴、浏览笔记和项目。文章、图鉴和媒体由 FastAPI 与 SQLite 管理，笔记和项目来自 GitHub。长期目标是把这些内容整理成可供检索的个人知识库。

## 本地启动

准备 uv、nvm 和 GNU Make。在 `client/` 执行一次 `nvm install` 安装项目指定的 Node.js 26。回到仓库根目录后运行以下命令。

```bash
make install
make api
```

另开终端执行 `make web`。默认首页为 [AdoruWorld](http://127.0.0.1:5173/adoru-world/)，接口文档为 [Swagger UI](http://127.0.0.1:8000/docs)。启用 Tailscale 监听后请使用 Vite 实际打印的地址。

后端默认启动时迁移本地 SQLite 数据库。希望用空库试运行时，请先按[后端指南](docs/2_后端uv启动.md)指定临时数据库和上传目录。管理页和内容写入需要管理员登录。首次启动后在服务器运行 `cat server/instance/setup-code`，打开「管理」创建首位管理员。

## 开发与部署

- [管理员登录、权限分配与密码恢复](docs/9_管理员登录与用户权限.md)
- [系统架构、API v2、备份恢复与部署](docs/8_系统架构与部署.md)
- [使用 uv 启动后端](docs/2_后端uv启动.md)和[使用 nvm 启动前端及配置 Tailscale](docs/3_前端启动.md)
- [火红视觉风格参考](docs/4_视觉风格参考.html)可在克隆后用浏览器打开
- [笔记目录与限流处理](docs/5_笔记目录与限流处理.md)、[文章列表与图鉴归档](docs/6_文章列表与图鉴归档.md)、[设置与城镇背景](docs/7_设置页面与城镇背景.md)

在仓库根目录运行 `make check` 完成静态检查、前后端测试、类型检查和生产构建。安装 Docker Compose 后可运行 `make docker-up`，默认仅在本机的 [8080 端口](http://127.0.0.1:8080/adoru-world/) 提供服务，数据保存在独立卷中。
