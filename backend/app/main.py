from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.core.config import get_settings
from app.core.rate_limit import limiter
from app.db.seed import seed_reference_data
from app.db.session import SessionLocal
from app.modules.admin.router import router as admin_router
from app.modules.auth.router import router as auth_router
from app.modules.crops.router import router as crops_router
from app.modules.knowledge.router import router as knowledge_router
from app.modules.lifecycle.router import router as lifecycle_router
from app.modules.markets.router import router as markets_router
from app.modules.notifications.router import router as notifications_router
from app.modules.questions.router import router as questions_router
from app.modules.schemes.router import router as schemes_router
from app.modules.users.router import router as users_router


@asynccontextmanager
async def lifespan(_app: FastAPI):
    try:
        with SessionLocal() as db:
            seed_reference_data(db)
    except Exception:
        pass
    yield


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title="AgriSathi API",
        description="Smart Agriculture Management Platform REST API (v1)",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.state.limiter = limiter
    app.add_exception_handler(
        RateLimitExceeded,
        _rate_limit_exceeded_handler,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "X-Requested-With"],
    )

    @app.get("/health", tags=["Health"])
    def health_check():
        return {"status": "ok", "service": "agrisathi-api", "version": "1.0.0"}

    prefix = settings.API_V1_PREFIX
    app.include_router(auth_router, prefix=prefix)
    app.include_router(users_router, prefix=prefix)
    app.include_router(crops_router, prefix=prefix)
    app.include_router(lifecycle_router, prefix=prefix)
    app.include_router(markets_router, prefix=prefix)
    app.include_router(schemes_router, prefix=prefix)
    app.include_router(knowledge_router, prefix=prefix)
    app.include_router(questions_router, prefix=prefix)
    app.include_router(notifications_router, prefix=prefix)
    app.include_router(admin_router, prefix=prefix)

    return app


app = create_app()
