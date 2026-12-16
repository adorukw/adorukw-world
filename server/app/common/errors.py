import logging
from http import HTTPStatus

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
from starlette.exceptions import HTTPException

from .contracts import ErrorDetail, Failure, Issue

log = logging.getLogger(__name__)


class DomainError(Exception):
    def __init__(self, message: str, status: int = 422):
        super().__init__(message)
        self.status = status


def fail(status: int, message: str, *, details=None, headers=None):
    # 保持不同 Python 版本的 422 错误码一致。
    try:
        code = "UNPROCESSABLE_ENTITY" if status == 422 else HTTPStatus(status).name
    except ValueError:
        code = "HTTP_ERROR"
    body = Failure(error=ErrorDetail(code=code, message=message, details=details or []))
    return JSONResponse(body.model_dump(), status_code=status, headers=headers)


def install_handlers(app: FastAPI):
    @app.exception_handler(RequestValidationError)
    async def invalid(request: Request, exc: RequestValidationError):
        issues = [Issue(field=".".join(map(str, e["loc"])), message=e["msg"]) for e in exc.errors()]
        return fail(422, "请检查请求参数", details=issues)

    @app.exception_handler(DomainError)
    async def business(request: Request, exc: DomainError):
        return fail(exc.status, str(exc))

    @app.exception_handler(HTTPException)
    async def http(request: Request, exc: HTTPException):
        return fail(exc.status_code, str(exc.detail), headers=exc.headers)

    @app.exception_handler(IntegrityError)
    async def conflict(request: Request, exc: IntegrityError):
        return fail(409, "记录重复或仍有关联数据")

    @app.exception_handler(Exception)
    async def unexpected(request: Request, exc: Exception):
        log.exception("请求处理失败 %s %s", request.method, request.url.path)
        return fail(500, "服务器内部错误")
