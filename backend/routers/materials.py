"""备件库路由"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from sqlalchemy.orm import Session

from database import SessionLocal
import schemas
import services

router = APIRouter(prefix="/api/materials", tags=["materials"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("", response_model=schemas.PaginatedMaterials)
def list_materials(
    search: str | None = Query(None, description="按编号/名称/型号搜索"),
    category: str | None = Query(None, description="按分类筛选"),
    low_stock: bool = Query(False, description="仅显示低库存"),
    page: int = Query(1, ge=1),
    page_size: int = Query(12, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return services.get_materials(
        db, search=search, category=category, low_stock_only=low_stock,
        page=page, page_size=page_size,
    )


@router.get("/categories", response_model=list[str])
def list_categories(db: Session = Depends(get_db)):
    return services.get_categories(db)


@router.get("/{material_id}", response_model=schemas.MaterialOut)
def get_material(material_id: int, db: Session = Depends(get_db)):
    material = services.get_material(db, material_id)
    if not material:
        raise HTTPException(status_code=404, detail="备件不存在")
    return services._material_to_out(material)


@router.post("", response_model=schemas.MaterialOut, status_code=201)
def create_material(payload: schemas.MaterialCreate, db: Session = Depends(get_db)):
    try:
        material = services.create_material(db, payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return services._material_to_out(material)


@router.put("/{material_id}", response_model=schemas.MaterialOut)
def update_material(
    material_id: int, payload: schemas.MaterialUpdate, db: Session = Depends(get_db)
):
    try:
        material = services.update_material(db, material_id, payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    if not material:
        raise HTTPException(status_code=404, detail="备件不存在")
    return services._material_to_out(material)


@router.delete("/{material_id}", response_model=schemas.MsgResponse)
def delete_material(material_id: int, db: Session = Depends(get_db)):
    if not services.delete_material(db, material_id):
        raise HTTPException(status_code=404, detail="备件不存在")
    return schemas.MsgResponse(message="已删除")


@router.post("/{material_id}/photos", response_model=schemas.MaterialOut)
async def upload_photos(
    material_id: int,
    files: list[UploadFile] = File(...),
    db: Session = Depends(get_db),
):
    if not services.get_material(db, material_id):
        raise HTTPException(status_code=404, detail="备件不存在")
    for f in files:
        data = await f.read()
        try:
            services.upload_photo(db, material_id, data, f.filename or "upload.jpg")
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
    material = services.get_material(db, material_id)
    return services._material_to_out(material)


@router.delete(
    "/{material_id}/photos/{photo_id}", response_model=schemas.MsgResponse
)
def delete_photo(material_id: int, photo_id: int, db: Session = Depends(get_db)):
    if not services.delete_photo(db, material_id, photo_id):
        raise HTTPException(status_code=404, detail="照片不存在")
    return schemas.MsgResponse(message="已删除照片")


@router.patch(
    "/{material_id}/photos/{photo_id}/primary", response_model=schemas.MsgResponse
)
def set_primary(material_id: int, photo_id: int, db: Session = Depends(get_db)):
    if not services.set_primary_photo(db, material_id, photo_id):
        raise HTTPException(status_code=404, detail="照片不存在")
    return schemas.MsgResponse(message="已设为主图")
