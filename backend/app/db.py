import datetime
import json
from typing import Any, Dict, Optional
from sqlalchemy import create_engine, Column, Integer, Float, String, Text, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker, Session

DATABASE_URL = "sqlite:///./prediction_log.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class PredictionLog(Base):
    __tablename__ = "prediction_logs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    module = Column(String(50), nullable=False, index=True)
    model_version = Column(String(50), nullable=False, default="1.0.0")
    input_data = Column(Text, nullable=False)
    output_data = Column(Text, nullable=False)
    risk_score = Column(Float, nullable=False)
    risk_label = Column(String(50), nullable=False)
    timestamp = Column(DateTime, default=lambda: datetime.datetime.now(datetime.timezone.utc), nullable=False)

def init_db():
    Base.metadata.create_all(bind=engine)

# Auto-initialize tables
init_db()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def log_prediction(
    db: Session,
    module: str,
    inputs: Dict[str, Any],
    output: Dict[str, Any],
    risk_score: float,
    risk_label: str,
    model_version: str = "1.0.0"
) -> PredictionLog:
    entry = PredictionLog(
        module=module,
        model_version=model_version,
        input_data=json.dumps(inputs),
        output_data=json.dumps(output),
        risk_score=float(risk_score),
        risk_label=risk_label,
        timestamp=datetime.datetime.now(datetime.timezone.utc)
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry
