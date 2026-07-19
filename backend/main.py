"""FastAPI 应用入口"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

import config
from database import Base, engine
from routers import materials, compare, stats


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时建表
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="仓库物料比对识别系统 API",
    description="基于图像特征提取与比对的备件查找服务",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 静态资源：上传的图片
app.mount("/uploads", StaticFiles(directory=str(config.UPLOAD_DIR)), name="uploads")

# 路由
app.include_router(materials.router)
app.include_router(compare.router)
app.include_router(stats.router)


@app.get("/")
def root():
    return {"service": "warehouse-material-compare", "status": "running"}


@app.get("/api/health")
def health():
    return {"status": "ok"}
