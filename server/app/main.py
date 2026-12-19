from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api import register
from app.common.errors import install_handlers
from app.core.config import CORS_ORIGINS, PROJECT_NAME, UPLOAD_DIR, VERSION, settings
from app.core.database import engine, init_db
from app.modules.auth.store import initialize


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize()
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    if settings.auto_migrate:
        await init_db()
    try:
        yield
    finally:
        await engine.dispose()


def create_app():
    app = FastAPI(
        title=PROJECT_NAME,
        version=VERSION,
        lifespan=lifespan,
        description="v2 成功响应使用 data 字段，删除返回 204。错误包含 error.code、message 与 details。写入需 X-Adoru-Request 请求头，值为 1。",
        openapi_url="/openapi.json" if settings.docs else None,
    )
    if CORS_ORIGINS:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=CORS_ORIGINS,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
            expose_headers=["X-Missing-Files", "X-Backup-CLI"],
        )

    @app.middleware("http")
    async def private_data(request, call_next):
        response = await call_next(request)
        if request.url.path.startswith("/api/"):
            response.headers["Cache-Control"] = "private, no-store"
        return response

    install_handlers(app)
    register(app)
    app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR, check_dir=False), name="uploads")

    @app.get("/", tags=["系统"])
    async def root():
        return {"name": PROJECT_NAME, "version": VERSION}

    return app


app = create_app()
