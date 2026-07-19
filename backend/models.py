"""ORM 数据模型"""
from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Boolean,
    Float,
    ForeignKey,
    DateTime,
    Index,
)
from sqlalchemy.orm import relationship

from database import Base


class Material(Base):
    __tablename__ = "materials"

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(64), nullable=False, unique=True, index=True)
    name = Column(String(128), nullable=False)
    model = Column(String(128), default="")
    category = Column(String(64), default="", index=True)
    specification = Column(String(256), default="")
    stock_quantity = Column(Integer, nullable=False, default=0)
    low_stock_threshold = Column(Integer, nullable=False, default=5)
    location = Column(String(128), default="")
    remark = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    photos = relationship(
        "Photo",
        back_populates="material",
        cascade="all, delete-orphan",
        order_by="Photo.is_primary.desc(), Photo.created_at.asc()",
    )
    compare_logs = relationship(
        "CompareLog", back_populates="material", cascade="all, delete-orphan"
    )


class Photo(Base):
    __tablename__ = "photos"

    id = Column(Integer, primary_key=True, autoincrement=True)
    material_id = Column(
        Integer, ForeignKey("materials.id", ondelete="CASCADE"), nullable=False, index=True
    )
    filename = Column(String(256), nullable=False)
    is_primary = Column(Boolean, default=False)
    feature_vector = Column(Text)  # JSON 序列化特征向量
    created_at = Column(DateTime, default=datetime.utcnow)

    material = relationship("Material", back_populates="photos")


class CompareLog(Base):
    __tablename__ = "compare_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    uploaded_filename = Column(String(256), nullable=False)
    matched_material_id = Column(
        Integer, ForeignKey("materials.id", ondelete="SET NULL"), nullable=True
    )
    score = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    material = relationship("Material", back_populates="compare_logs")


Index("idx_photos_material_id", Photo.material_id)
Index("idx_materials_category", Material.category)
Index("idx_materials_code", Material.code)
