from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.db.mongo import connect_mongo, close_mongo
from app.routes.context_routes import router as context_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_mongo()
    yield
    await close_mongo()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="MongoDB se raw context extract karke same JSON dusri API ko forward karne wala FastAPI agent.",
    lifespan=lifespan,
)

allowed_origins = (
    ["*"]
    if settings.cors_allow_origins.strip() == "*"
    else [origin.strip() for origin in settings.cors_allow_origins.split(",") if origin.strip()]
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(context_router, prefix="/api/v1")
