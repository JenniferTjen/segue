from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import get_settings
from .db import init_db
from .errors import AppError
from .routers import calendar, occasions, play, spotify


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="Segue", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[get_settings().frontend_origin, "http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppError)
async def app_error_handler(_: Request, exc: AppError):
    return JSONResponse(status_code=exc.status_code, content={"code": exc.code, "message": exc.message})


@app.get("/health")
def health():
    return {"ok": True}


# The spike registered http://127.0.0.1:8888/callback in the Spotify dashboard, so serve that path too.
app.add_api_route("/callback", spotify.callback, methods=["GET"], include_in_schema=False)

app.include_router(occasions.router)
app.include_router(spotify.router)
app.include_router(play.router)
app.include_router(calendar.router)
