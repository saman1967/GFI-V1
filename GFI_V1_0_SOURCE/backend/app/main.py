from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import select, desc
from .config import settings
from .db import Base, engine, get_db
from . import models, schemas

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Global Future Intelligence API", version="1.0.0")

origins = [x.strip() for x in settings.cors_origins.split(",") if x.strip()]
app.add_middleware(
    CORSMiddleware, allow_origins=origins or ["*"],
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"]
)

@app.get("/health")
def health():
    return {"status": "ok", "service": "gfi-api", "version": "1.0.0"}

@app.get("/api/v1/overview")
def overview(db: Session = Depends(get_db)):
    return {
        "events": db.query(models.Event).count(),
        "predictions": db.query(models.Prediction).count(),
        "alerts": db.query(models.Alert).count(),
        "notice": "Counts reflect ingested records; no live forecasting is implied."
    }

@app.get("/api/v1/events")
def list_events(limit: int = 50, country_code: str | None = None, db: Session = Depends(get_db)):
    limit = max(1, min(limit, 200))
    q = select(models.Event).order_by(desc(models.Event.detected_at)).limit(limit)
    if country_code:
        q = select(models.Event).where(models.Event.country_code == country_code.upper()).order_by(
            desc(models.Event.detected_at)).limit(limit)
    return db.scalars(q).all()

@app.post("/api/v1/events", status_code=201)
def create_event(payload: schemas.EventCreate, db: Session = Depends(get_db)):
    event = models.Event(**payload.model_dump())
    db.add(event)
    db.commit()
    db.refresh(event)
    return event

@app.get("/api/v1/predictions")
def list_predictions(limit: int = 50, country_code: str | None = None, db: Session = Depends(get_db)):
    limit = max(1, min(limit, 200))
    q = select(models.Prediction).order_by(desc(models.Prediction.created_at)).limit(limit)
    if country_code:
        q = select(models.Prediction).where(
            models.Prediction.country_code == country_code.upper()
        ).order_by(desc(models.Prediction.created_at)).limit(limit)
    return db.scalars(q).all()

@app.post("/api/v1/predictions", status_code=201)
def create_prediction(payload: schemas.PredictionCreate, db: Session = Depends(get_db)):
    # Predictions are accepted as research records. Production scoring must come from
    # validated, versioned models and must retain evidence and calibration metadata.
    item = models.Prediction(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

@app.get("/api/v1/alerts")
def list_alerts(limit: int = 50, db: Session = Depends(get_db)):
    limit = max(1, min(limit, 200))
    return db.scalars(select(models.Alert).order_by(desc(models.Alert.created_at)).limit(limit)).all()

@app.get("/api/v1/sri-lanka")
def sri_lanka_overview(db: Session = Depends(get_db)):
    events = db.scalars(select(models.Event).where(models.Event.country_code == "LK")
                        .order_by(desc(models.Event.detected_at)).limit(30)).all()
    predictions = db.scalars(select(models.Prediction).where(models.Prediction.country_code == "LK")
                             .order_by(desc(models.Prediction.created_at)).limit(30)).all()
    return {"country": "Sri Lanka", "country_code": "LK",
            "events": events, "predictions": predictions}

@app.get("/api/v1/ai/status")
def ai_status():
    return {
        "cloud_ai": "not_configured",
        "local_ai": "hardware_detection_pending",
        "forecast_models": "not_trained",
        "message": "No verified forecasts are available until sources and models are configured."
    }
