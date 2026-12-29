import re
import threading
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from time import perf_counter
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.errors import register_exception_handlers
from app.core.i18n import t
from app.core.logging import configure_logging, logger
from app.database.session import SessionLocal, create_database_tables
from app.services.ingress_limits import IngressLimiter, IngressLimitMiddleware
from app.services.videos import recover_interrupted_videos


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    configure_logging()
    logger.info("Starting {}", settings.app_name)
    if settings.auto_create_database_tables and not settings.preview_read_only:
        if settings.is_production:
            logger.warning("AUTO_CREATE_DATABASE_TABLES is enabled in production; use Alembic migrations instead")
        create_database_tables()
    else:
        logger.info("Skipping automatic table creation; database schema is managed by Alembic")
    if not settings.preview_read_only and not settings.is_production and settings.recover_interrupted_tasks_on_startup:
        with SessionLocal() as db:
            recovered = recover_interrupted_videos(db)
        if recovered:
            logger.warning("Marked {} interrupted local video tasks retryable", recovered)
    worker = None
    if settings.in_process_worker and not settings.preview_read_only:
        from scripts.video_worker import main as run_worker
        wake, stop = threading.Event(), threading.Event()
        app.state.worker_wake = wake
        worker = threading.Thread(target=run_worker, args=(wake, stop), daemon=True)
        worker.start()
        wake.set()  # Check the durable queue once after a restart.
    try:
        yield
    finally:
        if worker is not None:
            stop.set()
            wake.set()
            worker.join(timeout=5)
            del app.state.worker_wake
        logger.info("Stopping {}", settings.app_name)


app = FastAPI(
    title=settings.app_name,
    version="0.2.0",
    summary="AI 视频知识管理平台",
    description="把收藏但没时间看的视频，自动转化为个人知识资产。",
    lifespan=lifespan,
)

app.add_middleware(
    IngressLimitMiddleware,
    limiter=IngressLimiter(
        settings.max_ingress_requests_per_peer_per_minute,
        settings.max_ingress_requests_per_minute,
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Request-ID", "Retry-After"],
)


@app.middleware("http")
async def trace_request(request: Request, call_next):
    request_id = uuid4().hex
    request.state.request_id = request_id
    started = perf_counter()
    status_code = 500
    try:
        try:
            if settings.preview_read_only and (
                request.method != "GET" or not re.fullmatch(
                    re.escape(settings.api_v1_prefix) + r"/videos(?:/categories|/[0-9a-fA-F-]{36})?",
                    request.url.path,
                )
            ):
                response = JSONResponse(status_code=403, content={"detail": "仅开放知识库只读预览"})
            else:
                response = await call_next(request)
        except Exception as exc:
            logger.error("Unhandled error request_id={} type={}", request_id, type(exc).__name__)
            response = JSONResponse(status_code=500, content={"detail": t("internal_server_error")})
        status_code = response.status_code
        wake = getattr(app.state, "worker_wake", None)
        if wake is not None and (status_code == 202 or (
            status_code == 200 and request.method == "GET" and request.url.path.endswith("/task")
        )):
            wake.set()
        response.headers["X-Request-ID"] = request_id
        return response
    finally:
        route = request.scope.get("route")
        route_path = getattr(route, "path", "<unmatched>")
        logger.info(
            "HTTP request_id={} method={} route={} status={} duration_ms={:.1f}",
            request_id, request.method, route_path, status_code, (perf_counter() - started) * 1000,
        )


register_exception_handlers(app)
app.include_router(api_router, prefix=settings.api_v1_prefix)


@app.get("/", include_in_schema=False)
def api_root() -> RedirectResponse:
    return RedirectResponse(url="/docs")


@app.get("/health", tags=["系统"], summary="应用健康检查", description="检查 VideoMind AI 后端服务是否正常运行。")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": settings.app_name, "language": settings.default_language}
