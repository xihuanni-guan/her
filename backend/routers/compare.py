"""比对路由"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from sqlalchemy.orm import Session

from database import SessionLocal
import config
import schemas
import services

router = APIRouter(prefix="/api/compare", tags=["compare"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("", response_model=schemas.CompareResponse)
async def compare(
    file: UploadFile = File(..., description="现场物料照片"),
    top_k: int = Query(config.DEFAULT_TOP_K, ge=1, le=20),
    min_score: float = Query(config.DEFAULT_MIN_SCORE, ge=0.0, le=1.0),
    db: Session = Depends(get_db),
):
    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="空文件")
    try:
        result = services.compare_image(
            db, data, file.filename or "compare.jpg", top_k=top_k, min_score=min_score
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return result


@router.get("/history", response_model=list[schemas.CompareLogItem])
def history(limit: int = Query(10, ge=1, le=50), db: Session = Depends(get_db)):
    return services.get_recent_compares(db, limit=limit)
