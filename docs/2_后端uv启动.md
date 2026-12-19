# 用 uv 启动后端

安装 [uv](https://docs.astral.sh/uv/getting-started/installation/)，用 `uv --version` 确认命令可用。项目要求 Python 3.11 或更高版本。以下命令从仓库根目录执行。

## 本地开发

```bash
uv sync --directory server --locked
uv run --directory server --locked python -m scripts.run
```

日常启动只需第二条命令。uv 使用 `server/.venv`，开发入口监视 `server/app/` 的代码变化。按 Ctrl+C 停止。启动时默认执行 Alembic 迁移，使用 `server/adoruworld.db` 和 `server/uploads/`。已有重要数据时先保存数据库和上传目录的副本。

打开 [系统信息](http://127.0.0.1:8000/api/v2/system/info) 或 [Swagger UI](http://127.0.0.1:8000/docs) 验证。需要更换端口时，在 `server/.env` 中设置 `UVICORN_PORT=8001`，并修改前端的 `DEV_PROXY_TARGET`。完整示例见 [server/.env.example](../server/.env.example)。进程环境变量优先，修改配置后重启服务。

首次启动会在 `server/instance/` 生成独立身份库和一次性初始化码。详见[管理员登录与用户权限](9_管理员登录与用户权限.md)。

## 隔离试运行

以下命令在 Linux 或 macOS 创建临时目录，内容库、身份库和上传文件都存放在其中。系统清理临时目录后这些数据可能丢失。

```bash
workdir="$(mktemp -d)"
DATABASE_URL="sqlite+aiosqlite:///$workdir/dev.db" UPLOAD_DIR="$workdir/uploads" AUTH_DIR="$workdir/instance" \
  uv run --directory server --locked python -m scripts.run
```

## 依赖与检查

使用 `uv add --directory server 包名` 添加运行依赖，开发工具加 `--dev`。提交 `pyproject.toml` 和 `uv.lock`。生产安装用 `uv sync --directory server --locked --no-dev`。在 `server/` 下运行以下命令，测试自动使用独立的临时库。

```bash
uv run --locked ruff check app scripts tests manage.py
uv run --locked ruff format --check app scripts tests manage.py
uv run --locked python -m pytest -q
```

迁移、备份和发布见[系统架构与部署](8_系统架构与部署.md)。
