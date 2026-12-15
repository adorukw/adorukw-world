# 用 uv 启动后端

先[安装 uv](https://docs.astral.sh/uv/getting-started/installation/)，用 `uv --version` 确认命令可用。项目要求 Python 3.11 或更高版本，uv 默认可以自动下载缺少的解释器。

## 日常开发

从仓库根目录执行下列命令。启动时 Alembic 会自动迁移数据库，默认使用 `server/adoruworld.db`。如果只想试运行，请先看下一节。

```bash
uv run --directory server --locked uvicorn app.main:app --reload
```

首次运行会根据 `server/uv.lock` 创建并同步 `server/.venv`，无需手动激活。首次下载依赖需要联网。`--directory server` 让应用从正确的目录加载模块和上传文件。

打开 [服务首页](http://127.0.0.1:8000/) 检查名称和版本，访问 [Swagger UI](http://127.0.0.1:8000/docs) 调试接口。修改 Python 文件后服务会自动重载。按 Ctrl+C 停止。端口占用时在命令末尾加 `--port 8001`，并同步调整访问地址和前端代理。

## 用临时数据库试运行

在 Linux 或 macOS 的仓库根目录执行。这里的环境变量只对本次启动生效。

```bash
DATABASE_URL="sqlite+aiosqlite:///$(mktemp -d)/dev.db" \
  uv run --directory server --locked uvicorn app.main:app --reload
```

临时数据库不会自动删除。上传操作仍会写入 `server/uploads/`。

## 维护依赖

从仓库根目录运行 `uv sync --directory server --locked` 可以只安装依赖。若提示锁文件过期，先确认 `server/pyproject.toml` 的变更，再运行 `uv lock --directory server` 并提交更新后的锁文件。新增运行依赖时使用 `uv add --directory server 包名`，同时更新保留给 pip 用户的 `server/requirements.txt`。
