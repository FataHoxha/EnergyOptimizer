from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routers import battery, forecast, free_consumption
from app.db.session import create_db_and_tables


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables()
    yield


app = FastAPI(title="EnergyOptimizer", version="0.1.0", lifespan=lifespan)

# All api routers
app.include_router(battery.router)
app.include_router(forecast.router)
app.include_router(free_consumption.router)


@app.get("/")
async def root():
    return {"message": "Welcome to EnergyOptimizer API"}
