from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api import auth, events, penalties, audit, ai_timing
from app.core.config import settings
from app.db import engine
from app.models import Base

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(auth.router)
app.include_router(events.router)
app.include_router(penalties.router)
app.include_router(audit.router)
app.include_router(ai_timing.router)

app.mount("/", StaticFiles(directory="app/static", html=True), name="static")
