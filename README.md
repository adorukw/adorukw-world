# AdoruWorld

[外部参考](references/README.md) · [项目协作约定](AGENTS.md) · [部署指南](deploy/README.md)

AdoruWorld 是一个个人站点，用来写文章、整理图鉴、浏览笔记和项目。文章、图鉴和媒体由 FastAPI 与 SQLite 管理，笔记和项目来自 GitHub。长期目标是把这些内容整理成可供检索的个人知识库。

## 快速启动

在本仓库执行 [Make 命令](Makefile)。`deploy/` 存放本站路由和用户服务模板。`client/` 存放前端，`server/` 存放后端，`docs/` 收录设计和操作说明。

```bash
make install   # 首次安装或更新依赖
make dev       # 本地开发，Ctrl+C 退出
```

`make dev` 会复用正在运行的正式 API。用 `make test` 检查，`make build` 构建，`make deploy` 发布并重启后台服务。

直接打开[开发首页](http://127.0.0.1:5174/adoru-world/)或[接口文档](http://127.0.0.1:8001/docs)。远程用[单端口 SSH 转发](docs/12_通过SSH跳板访问博客.md)。

首次启动自动创建空的 SQLite 内容库，后续启动自动迁移。希望在独立目录试运行时，请先按[后端指南](docs/2_后端uv启动.md)指定临时数据库和上传目录。管理页和内容写入需要管理员登录。首次启动后从项目根目录运行 `cat server/instance/setup-code`，打开「管理」创建首位管理员。

## 开发与部署

- [从空库开始写文章、记录图鉴和管理站点](docs/10_内容管理与图鉴记录.md)
- [站点数据导入、导出与清空](docs/11_站点数据导入导出与清空.md)
- [管理员登录、权限分配与密码恢复](docs/9_管理员登录与用户权限.md)
- [系统架构、API v2、备份恢复与部署](docs/8_系统架构与部署.md)
- [后端配置与检查](docs/2_后端uv启动.md)和[前端开发与 SSH 转发](docs/3_前端启动.md)
- [火红视觉风格参考](docs/4_视觉风格参考.html)可在克隆后用浏览器打开
- [笔记目录与限流处理](docs/5_笔记目录与限流处理.md)、[文章列表与图鉴归档](docs/6_文章列表与图鉴归档.md)、[设置与城镇背景](docs/7_设置页面与城镇背景.md)

本地检查命令见[开发入口](docs/8_系统架构与部署.md#1-开发入口)。

## 目录结构

```text
adorukw-world/
├── client/
│   ├── src/
│   │   ├── app/        # Vue 入口、根组件与路由
│   │   ├── modules/    # 业务模块：shell、site、posts、catalog、dex、media、notes、search、auth、library、backup、admin
│   │   ├── shared/     # 请求、配置、类型、工具、组合函数与通用 UI
│   │   ├── styles/     # 全局样式与页面主题
│   │   └── assets/     # 音频、字体与界面素材
│   ├── tests/          # 前端单元测试
│   └── scripts/        # 笔记目录生成脚本
├── server/
│   ├── app/
│   │   ├── main.py     # FastAPI 装配与生命周期
│   │   ├── api.py      # 路由聚合与成功响应包装
│   │   ├── core/       # 配置、数据库与迁移入口
│   │   ├── shared/     # 契约、异常、会话依赖与通用查询
│   │   └── modules/    # 业务模块
│   ├── tests/          # 后端测试
│   └── scripts/        # 管理与数据脚本
├── deploy/             # 部署与网关模板
├── docs/               # 项目文档
└── references/         # 外部参考资料
```
