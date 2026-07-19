"""Pydantic 数据模型"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class PhotoOut(BaseModel):
    id: int
    material_id: int
    filename: str
    url: str
    is_primary: bool
    created_at: datetime

    class Config:
        from_attributes = True


class MaterialBase(BaseModel):
    code: str = Field(..., description="备件编号")
    name: str = Field(..., description="备件名称")
    model: str = Field("", description="型号")
    category: str = Field("", description="分类")
    specification: str = Field("", description="规格")
    stock_quantity: int = Field(0, ge=0, description="库存数量")
    low_stock_threshold: int = Field(5, ge=0, description="低库存阈值")
    location: str = Field("", description="存放位置")
    remark: str = Field("", description="备注")


class MaterialCreate(MaterialBase):
    pass


class MaterialUpdate(BaseModel):
    code: Optional[str] = None
    name: Optional[str] = None
    model: Optional[str] = None
    category: Optional[str] = None
    specification: Optional[str] = None
    stock_quantity: Optional[int] = Field(None, ge=0)
    low_stock_threshold: Optional[int] = Field(None, ge=0)
    location: Optional[str] = None
    remark: Optional[str] = None


class MaterialOut(MaterialBase):
    id: int
    created_at: datetime
    updated_at: datetime
    photos: list[PhotoOut] = []

    class Config:
        from_attributes = True


class MaterialListItem(BaseModel):
    id: int
    code: str
    name: str
    model: str
    category: str
    specification: str
    stock_quantity: int
    low_stock_threshold: int
    location: str
    remark: str
    primary_photo_url: Optional[str] = None
    photo_count: int = 0
    is_low_stock: bool = False
    created_at: datetime

    class Config:
        from_attributes = True


class PaginatedMaterials(BaseModel):
    items: list[MaterialListItem]
    total: int
    page: int
    page_size: int


class CompareResultItem(BaseModel):
    material: MaterialOut
    photo_url: str
    score: float


class CompareResponse(BaseModel):
    uploaded_url: str
    results: list[CompareResultItem]
    total_compared: int


class CompareLogItem(BaseModel):
    id: int
    uploaded_filename: str
    uploaded_url: str
    matched_material: Optional[MaterialListItem] = None
    score: float
    created_at: datetime


class StatsResponse(BaseModel):
    total_materials: int
    total_photos: int
    low_stock_count: int
    today_compare_count: int
    category_distribution: list[dict]
    low_stock_materials: list[MaterialListItem]
    recent_compares: list[CompareLogItem]


class MsgResponse(BaseModel):
    message: str
