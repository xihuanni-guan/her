"""业务逻辑层"""
from __future__ import annotations

import json
import os
import uuid
from datetime import datetime, date
from typing import Optional

from sqlalchemy import func, desc
from sqlalchemy.orm import Session

import config
from feature_extractor import extractor
from models import Material, Photo, CompareLog
import schemas


# ---------- 文件存储辅助 ----------

def _allowed_file(filename: str) -> bool:
    ext = os.path.splitext(filename)[1].lower()
    return ext in config.ALLOWED_EXTENSIONS


def _save_upload(file_bytes: bytes, original_filename: str) -> str:
    """保存上传文件到 uploads 目录，返回生成的文件名"""
    ext = os.path.splitext(original_filename)[1].lower() or ".jpg"
    filename = f"{uuid.uuid4().hex}{ext}"
    path = config.UPLOAD_DIR / filename
    path.write_bytes(file_bytes)
    return filename


def _photo_url(filename: str) -> str:
    return f"/uploads/{filename}"


# ---------- 备件 CRUD ----------

def get_materials(
    db: Session,
    search: Optional[str] = None,
    category: Optional[str] = None,
    low_stock_only: bool = False,
    page: int = 1,
    page_size: int = 12,
) -> schemas.PaginatedMaterials:
    query = db.query(Material)
    if search:
        like = f"%{search}%"
        query = query.filter(
            (Material.code.ilike(like))
            | (Material.name.ilike(like))
            | (Material.model.ilike(like))
            | (Material.specification.ilike(like))
        )
    if category:
        query = query.filter(Material.category == category)
    if low_stock_only:
        query = query.filter(Material.stock_quantity <= Material.low_stock_threshold)

    total = query.count()
    items = (
        query.order_by(Material.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    list_items: list[schemas.MaterialListItem] = []
    for m in items:
        primary = next((p for p in m.photos if p.is_primary), None)
        if not primary and m.photos:
            primary = m.photos[0]
        list_items.append(
            schemas.MaterialListItem(
                id=m.id,
                code=m.code,
                name=m.name,
                model=m.model,
                category=m.category,
                specification=m.specification,
                stock_quantity=m.stock_quantity,
                low_stock_threshold=m.low_stock_threshold,
                location=m.location,
                remark=m.remark,
                primary_photo_url=_photo_url(primary.filename) if primary else None,
                photo_count=len(m.photos),
                is_low_stock=m.stock_quantity <= m.low_stock_threshold,
                created_at=m.created_at,
            )
        )
    return schemas.PaginatedMaterials(
        items=list_items, total=total, page=page, page_size=page_size
    )


def get_material(db: Session, material_id: int) -> Optional[Material]:
    return db.query(Material).filter(Material.id == material_id).first()


def get_material_by_code(db: Session, code: str) -> Optional[Material]:
    return db.query(Material).filter(Material.code == code).first()


def create_material(db: Session, payload: schemas.MaterialCreate) -> Material:
    if get_material_by_code(db, payload.code):
        raise ValueError(f"备件编号已存在: {payload.code}")
    material = Material(**payload.model_dump())
    db.add(material)
    db.commit()
    db.refresh(material)
    return material


def update_material(
    db: Session, material_id: int, payload: schemas.MaterialUpdate
) -> Optional[Material]:
    material = get_material(db, material_id)
    if not material:
        return None
    data = payload.model_dump(exclude_unset=True)
    if "code" in data and data["code"] != material.code:
        if get_material_by_code(db, data["code"]):
            raise ValueError(f"备件编号已存在: {data['code']}")
    for k, v in data.items():
        setattr(material, k, v)
    material.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(material)
    return material


def delete_material(db: Session, material_id: int) -> bool:
    material = get_material(db, material_id)
    if not material:
        return False
    # 删除关联图片文件
    for p in material.photos:
        _remove_photo_file(p.filename)
    db.delete(material)
    db.commit()
    return True


# ---------- 照片管理 ----------

def upload_photo(
    db: Session, material_id: int, file_bytes: bytes, original_filename: str
) -> Optional[Photo]:
    material = get_material(db, material_id)
    if not material:
        return None
    if not _allowed_file(original_filename):
        raise ValueError(f"不支持的文件类型: {original_filename}")

    filename = _save_upload(file_bytes, original_filename)

    # 提取特征向量
    try:
        feature_vec = extractor.extract_from_bytes(file_bytes)
        feature_text = extractor.serialize(feature_vec)
    except Exception as e:
        # 特征提取失败仍保留图片，但记录日志
        print(f"[WARN] 特征提取失败 {filename}: {e}")
        feature_text = None

    # 若该备件暂无主图，则设为主图
    is_primary = len(material.photos) == 0
    photo = Photo(
        material_id=material_id,
        filename=filename,
        is_primary=is_primary,
        feature_vector=feature_text,
    )
    db.add(photo)
    db.commit()
    db.refresh(photo)
    return photo


def delete_photo(db: Session, material_id: int, photo_id: int) -> bool:
    photo = (
        db.query(Photo)
        .filter(Photo.id == photo_id, Photo.material_id == material_id)
        .first()
    )
    if not photo:
        return False
    was_primary = photo.is_primary
    _remove_photo_file(photo.filename)
    db.delete(photo)
    db.commit()
    # 若删除的是主图，则重新指定
    if was_primary:
        next_photo = (
            db.query(Photo)
            .filter(Photo.material_id == material_id)
            .order_by(Photo.created_at.asc())
            .first()
        )
        if next_photo:
            next_photo.is_primary = True
            db.commit()
    return True


def set_primary_photo(db: Session, material_id: int, photo_id: int) -> bool:
    photo = (
        db.query(Photo)
        .filter(Photo.id == photo_id, Photo.material_id == material_id)
        .first()
    )
    if not photo:
        return False
    db.query(Photo).filter(Photo.material_id == material_id).update(
        {Photo.is_primary: False}
    )
    photo.is_primary = True
    db.commit()
    return True


def _remove_photo_file(filename: str) -> None:
    path = config.UPLOAD_DIR / filename
    if path.exists():
        try:
            path.unlink()
        except OSError:
            pass


# ---------- 比对 ----------

def compare_image(
    db: Session,
    file_bytes: bytes,
    original_filename: str,
    top_k: int = config.DEFAULT_TOP_K,
    min_score: float = config.DEFAULT_MIN_SCORE,
) -> schemas.CompareResponse:
    # 提取查询图特征
    query_vec = extractor.extract_from_bytes(file_bytes)

    # 保存上传图（用于前端预览）
    uploaded_filename = _save_upload(file_bytes, original_filename)
    uploaded_url = _photo_url(uploaded_filename)

    # 加载所有备件照片的特征向量
    photos = db.query(Photo).filter(Photo.feature_vector.isnot(None)).all()
    candidates = [
        (p.id, extractor.deserialize(p.feature_vector)) for p in photos
    ]
    scores = extractor.batch_cosine_similarity(query_vec, candidates)

    # 过滤最低分并取 Top-K
    scored = [(pid, sc) for pid, sc in scores if sc >= min_score][:top_k]

    results: list[schemas.CompareResultItem] = []
    matched_material_id = None
    matched_score = 0.0
    photo_map = {p.id: p for p in photos}
    for pid, score in scored:
        p = photo_map.get(pid)
        if not p:
            continue
        material = p.material
        if not material:
            continue
        if matched_material_id is None:
            matched_material_id = material.id
            matched_score = score
        results.append(
            schemas.CompareResultItem(
                material=_material_to_out(material),
                photo_url=_photo_url(p.filename),
                score=round(score, 4),
            )
        )

    # 记录比对日志
    log = CompareLog(
        uploaded_filename=uploaded_filename,
        matched_material_id=matched_material_id,
        score=matched_score,
    )
    db.add(log)
    db.commit()

    return schemas.CompareResponse(
        uploaded_url=uploaded_url,
        results=results,
        total_compared=len(candidates),
    )


def get_recent_compares(db: Session, limit: int = 5) -> list[schemas.CompareLogItem]:
    logs = (
        db.query(CompareLog)
        .order_by(CompareLog.created_at.desc())
        .limit(limit)
        .all()
    )
    items: list[schemas.CompareLogItem] = []
    for log in logs:
        mat = log.material
        mat_item = None
        if mat:
            primary = next((p for p in mat.photos if p.is_primary), None) or (
                mat.photos[0] if mat.photos else None
            )
            mat_item = schemas.MaterialListItem(
                id=mat.id,
                code=mat.code,
                name=mat.name,
                model=mat.model,
                category=mat.category,
                specification=mat.specification,
                stock_quantity=mat.stock_quantity,
                low_stock_threshold=mat.low_stock_threshold,
                location=mat.location,
                remark=mat.remark,
                primary_photo_url=_photo_url(primary.filename) if primary else None,
                photo_count=len(mat.photos),
                is_low_stock=mat.stock_quantity <= mat.low_stock_threshold,
                created_at=mat.created_at,
            )
        items.append(
            schemas.CompareLogItem(
                id=log.id,
                uploaded_filename=log.uploaded_filename,
                uploaded_url=_photo_url(log.uploaded_filename),
                matched_material=mat_item,
                score=round(log.score, 4),
                created_at=log.created_at,
            )
        )
    return items


# ---------- 统计 ----------

def get_stats(db: Session) -> schemas.StatsResponse:
    total_materials = db.query(func.count(Material.id)).scalar() or 0
    total_photos = db.query(func.count(Photo.id)).scalar() or 0
    low_stock_count = (
        db.query(func.count(Material.id))
        .filter(Material.stock_quantity <= Material.low_stock_threshold)
        .scalar()
        or 0
    )
    today = date.today()
    today_compare_count = (
        db.query(func.count(CompareLog.id))
        .filter(func.date(CompareLog.created_at) == today)
        .scalar()
        or 0
    )

    # 分类分布
    rows = (
        db.query(Material.category, func.count(Material.id))
        .group_by(Material.category)
        .all()
    )
    category_distribution = [
        {"category": cat or "未分类", "count": cnt} for cat, cnt in rows if cnt > 0
    ]
    category_distribution.sort(key=lambda x: x["count"], reverse=True)

    # 低库存备件
    low_stock_materials = (
        db.query(Material)
        .filter(Material.stock_quantity <= Material.low_stock_threshold)
        .order_by(Material.stock_quantity.asc())
        .limit(10)
        .all()
    )
    low_stock_list = [_material_to_list_item(m) for m in low_stock_materials]

    recent_compares = get_recent_compares(db, limit=5)

    return schemas.StatsResponse(
        total_materials=total_materials,
        total_photos=total_photos,
        low_stock_count=low_stock_count,
        today_compare_count=today_compare_count,
        category_distribution=category_distribution,
        low_stock_materials=low_stock_list,
        recent_compares=recent_compares,
    )


def get_categories(db: Session) -> list[str]:
    rows = (
        db.query(Material.category)
        .filter(Material.category != "")
        .distinct()
        .order_by(Material.category)
        .all()
    )
    return [r[0] for r in rows]


# ---------- 内部转换 ----------

def _material_to_out(m: Material) -> schemas.MaterialOut:
    return schemas.MaterialOut(
        id=m.id,
        code=m.code,
        name=m.name,
        model=m.model,
        category=m.category,
        specification=m.specification,
        stock_quantity=m.stock_quantity,
        low_stock_threshold=m.low_stock_threshold,
        location=m.location,
        remark=m.remark,
        created_at=m.created_at,
        updated_at=m.updated_at,
        photos=[
            schemas.PhotoOut(
                id=p.id,
                material_id=p.material_id,
                filename=p.filename,
                url=_photo_url(p.filename),
                is_primary=p.is_primary,
                created_at=p.created_at,
            )
            for p in m.photos
        ],
    )


def _material_to_list_item(m: Material) -> schemas.MaterialListItem:
    primary = next((p for p in m.photos if p.is_primary), None) or (
        m.photos[0] if m.photos else None
    )
    return schemas.MaterialListItem(
        id=m.id,
        code=m.code,
        name=m.name,
        model=m.model,
        category=m.category,
        specification=m.specification,
        stock_quantity=m.stock_quantity,
        low_stock_threshold=m.low_stock_threshold,
        location=m.location,
        remark=m.remark,
        primary_photo_url=_photo_url(primary.filename) if primary else None,
        photo_count=len(m.photos),
        is_low_stock=m.stock_quantity <= m.low_stock_threshold,
        created_at=m.created_at,
    )
