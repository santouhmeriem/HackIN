from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import sessionmaker

from app.auth import router as auth_router
from app.config import settings
from app.database import build_engine, create_tables
from app.listings import router as listings_router
from app.manager import router as manager_router
from app.orders import router as orders_router


def create_app(database_url: str | None = None) -> FastAPI:
    engine = build_engine(database_url)

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncGenerator[None, None]:
        create_tables(application.state.engine)
        yield
        application.state.engine.dispose()

    application = FastAPI(
        title="Mizan API",
        description="Backend API for Mizan's agricultural marketplace and supply-management workflows.",
        version="0.1.0",
        lifespan=lifespan,
    )
    application.state.engine = engine
    application.state.session_factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    application.include_router(auth_router)
    application.include_router(listings_router)
    application.include_router(orders_router)
    application.include_router(manager_router)

    @application.get("/health", tags=["health"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return application


app = create_app()
