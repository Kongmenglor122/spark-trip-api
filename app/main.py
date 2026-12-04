from fastapi import FastAPI
from app.routers import health
from app import auth

app = FastAPI()

app.include_router(health.router)
app.include_router(auth.router)

