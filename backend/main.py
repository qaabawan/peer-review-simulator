# backend/main.py
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from models import models  # noqa: ensures models are registered before create_all
from api.routes import router

app = FastAPI(title="Multi-Agent Academic Peer Review Simulator")

# Create tables on startup (fine for a coursework deployment; use Alembic for real prod)
Base.metadata.create_all(bind=engine)

origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins + ["*"],  # "*" kept permissive for quick deployment/demo
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")


@app.get("/")
def root():
    return {"status": "ok", "service": "Multi-Agent Academic Peer Review Simulator"}


@app.get("/health")
def health():
    return {"status": "healthy"}
