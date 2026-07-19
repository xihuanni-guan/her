"""应用配置"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# 数据库
DATABASE_URL = f"sqlite:///{BASE_DIR / 'warehouse.db'}"

# 上传目录
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

# 比对默认参数
DEFAULT_TOP_K = 6
DEFAULT_MIN_SCORE = 0.1

# 允许的图片扩展名
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

# CORS
CORS_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:4173",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:4173",
]
