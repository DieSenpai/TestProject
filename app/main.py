from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.v1 import router

from app.core.configs import settings
from app.core.database import Base, engine


@asynccontextmanager
async def lifespan(*args, **kwargs):
    # Load the ML model
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    yield
    print("CLEAR SHIT")


app = FastAPI(title="TestProject", version="1", lifespan=lifespan)
app.include_router(router, prefix="/v1")


@app.get("/")
async def root():
    return {
        "message": "Wallet service",
        "version": settings.VERSION,
        "docs": "/docs"
    }
