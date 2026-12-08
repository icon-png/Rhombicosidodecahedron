from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title="Ромбоикосододекаэдр API",
    description="Backend интернет-магазина коллекционных 3D-фигурок",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/health", tags=["health"])
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "backend"}


@app.get("/", include_in_schema=False)
async def root() -> dict[str, str]:
    return {"name": "Ромбоикосододекаэдр API", "docs": "/docs", "health": "/health"}
