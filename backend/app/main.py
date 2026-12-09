from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database.connection import engine, Base, SessionLocal
from app.seeds.demo_data import seed_demo_dataset
from app.ml.predictor import predictor

from app.routers import (
    system,
    dashboard,
    experiments,
    results,
    analysis,
    predictions,
    dataset
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Ensure tables exist
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # Experiments left RUNNING by a previous server process can never finish
        from app.database.models import Experiment
        for e in db.query(Experiment).filter(Experiment.status.in_(['RUNNING', 'PENDING'])).all():
            if e.stage is not None or e.status == 'RUNNING':
                e.status, e.stage, e.error_message = 'FAILED', 'DONE', 'Interrupted by server restart.'
        db.commit()
        # Seed demo dataset if database has no records
        seed_demo_dataset(db, force=False)
        # Pre-train ML baseline model
        predictor.train(db, None)
    finally:
        db.close()
    yield

app = FastAPI(
    title="GreenBench API",
    description="An Automated Framework for Empirical Analysis and Prediction of Software Energy Consumption",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(system.router)
app.include_router(dashboard.router)
app.include_router(experiments.router)
app.include_router(results.router)
app.include_router(analysis.router)
app.include_router(predictions.router)
app.include_router(dataset.router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
