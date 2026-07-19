"""统计路由"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import SessionLocal
import schemas
import services

router = APIRouter(prefix="/api/stats", tags=["stats"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("", response_model=schemas.StatsResponse)
def stats(db: Session = Depends(get_db)):
    return services.get_stats(db)
