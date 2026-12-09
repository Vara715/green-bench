from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Dict, Any

from app.database.connection import get_db
from app.database.schemas import PredictionRequest, PredictionResponse, MLModelMetrics
from app.ml.predictor import predictor

router = APIRouter(prefix="/api/predictions", tags=["Predictions"])

@router.post("/train", response_model=Dict[str, Any])
def train_model(data_source: Optional[str] = Query(None), db: Session = Depends(get_db)):
    """
    Trains the scikit-learn Linear Regression model on available dataset records.
    Returns MAE, RMSE, R², sample count, and features.
    """
    metrics = predictor.train(db, data_source)
    return metrics

@router.post("/predict", response_model=Dict[str, Any])
def predict_energy(payload: PredictionRequest, data_source: Optional[str] = Query(None), db: Session = Depends(get_db)):
    """
    Predicts estimated energy consumption in Joules for the specified configuration.
    """
    pred_result = predictor.predict(payload.model_dump(), db, data_source)
    return pred_result
