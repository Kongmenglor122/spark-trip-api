from fastapi import FastAPI
from app.routers import health, trips
from app import auth

app = FastAPI()

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(trips.router)

## version="0.1.1"