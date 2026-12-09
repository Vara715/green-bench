from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.cors import CORSMiddleware
from app.database.connection import SessionLocal
from app.database.migrate import migrate
from app.research.controller import recover, Busy
from app.seeds.demo_data import seed_demo_dataset
from app.routers import system, experiments, research


@asynccontextmanager
async def lifespan(app):
    migrate()
    recover()
    with SessionLocal() as db:
        seed_demo_dataset(db)
    yield


app = FastAPI(title="GreenBench", version="2.0", lifespan=lifespan)
local_origins = ["http://127.0.0.1:5173", "http://localhost:5173"]
app.add_middleware(
    TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"]
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=local_origins,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.middleware("http")
async def check_browser_writes(request: Request, call_next):
    origin = request.headers.get("origin")
    if (
        request.method == "POST"
        and origin
        and origin not in [*local_origins, str(request.base_url).rstrip("/")]
    ):
        return JSONResponse({"detail": "Unrecognized browser origin"}, status_code=403)
    return await call_next(request)


@app.exception_handler(ValueError)
async def invalid(request: Request, exc: ValueError):
    return JSONResponse(
        {"detail": str(exc)}, status_code=409 if isinstance(exc, Busy) else 422
    )


@app.exception_handler(KeyError)
async def missing(request: Request, exc: KeyError):
    return JSONResponse({"detail": str(exc)}, status_code=404)


app.include_router(system.router)
app.include_router(research.router)
app.include_router(experiments.router)
