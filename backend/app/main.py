from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.responses import JSONResponse
from starlette.requests import Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from sqlalchemy import text

from app.config import settings
from app.database import init_db
from app.services.auth_service import get_current_user

from app.api import (
    upload,
    datasets,
    analysis,
    anomalies,
    performance,
    reports,
    chat,
    settings as settings_api,
    auth,
    documents,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="InsightForge",
    description=(
        "Autonomous Business Intelligence "
        "and Anomaly Analyst"
    ),
    version="1.0.0",
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=settings.allowed_hosts,
)

@app.middleware("http")
async def validate_request_origin(request: Request, call_next):
    origin = request.headers.get("origin")
    if (
        request.method in {"POST", "PUT", "PATCH", "DELETE"}
        and origin
        and origin not in settings.cors_origins
    ):
        return JSONResponse(
            status_code=403,
            content={"detail": "Request origin is not allowed."},
        )
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    return response


api_routers = (
    (auth.router, "Authentication"),
    (documents.router, "Documents"),
    (upload.router, "Upload"),
    (datasets.router, "Datasets"),
    (analysis.router, "Analysis"),
    (anomalies.router, "Anomalies"),
    (performance.router, "Performance"),
    (reports.router, "Reports"),
    (chat.router, "Chat"),
    (settings_api.router, "Settings"),
)

for router, tag in api_routers:
    guarded = router is not auth.router
    route_dependencies = [Depends(get_current_user)] if guarded else []
    app.include_router(
        router,
        prefix="/api/v1",
        tags=[tag],
        dependencies=route_dependencies,
    )
    app.include_router(
        router,
        prefix="/api",
        tags=[tag],
        include_in_schema=False,
        dependencies=route_dependencies,
    )


@app.get("/api/v1/health", tags=["Health"])
@app.get("/health", tags=["Health"])
def health():
    return {
        "status": "healthy",
        "service": "insightforge",
        "version": "1.0.0",
    }


@app.get("/ready", tags=["Health"])
def readiness():
    from app.database import engine

    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    if settings.ASYNC_ANALYSIS:
        from redis import Redis

        Redis.from_url(
            settings.REDIS_URL,
            socket_connect_timeout=2,
            socket_timeout=2,
        ).ping()
    return {"status": "ready", "service": "insightforge"}