from fastapi import FastAPI

from app import auth
from app.routers import health, trips

app = FastAPI(version="0.1.1")

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(trips.router)