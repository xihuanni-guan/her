# 仓库物料比对识别系统

基于图像特征提取与比对的备件查找系统。现场故障处理时，上传一张物料照片即可自动比对备件库，返回相似度最高的候选备件（编号、型号、库存、位置）。

## 技术栈

- **后端**：Python + FastAPI + SQLAlchemy + SQLite + OpenCV/scikit-image（图像特征提取）
- **前端**：Vue 3 + Element Plus + Vite + Tailwind CSS + Pinia

## 特征提取策略

多特征融合（无需下载预训练模型，轻量快速）：

| 特征 | 维度 | 作用 |
|------|------|------|
| HSV 颜色直方图 | 64 | 颜色分布 |
| HOG 方向梯度 | 81 | 形状与边缘 |
| LBP 局部二值模式 | 26 | 纹理 |
| 全局统计 | 8 | 均值/方差 |

总维度约 179，L2 归一化后存 SQLite，比对用余弦相似度。

## 目录结构

```
backend/          FastAPI 后端
  main.py         应用入口
  feature_extractor.py   特征提取核心
  services.py     业务逻辑
  routers/        API 路由
  seed_data.py    种子数据生成
  test_samples/   可直接用于测试比对的现场图
src/              Vue 3 前端
  pages/          4 个页面
  components/     复用组件
  lib/api.ts      API 客户端
.trae/documents/  PRD 与技术架构文档
```

## 快速启动

### 1. 安装依赖

```bash
# 后端
pip install -r backend/requirements.txt

# 前端
pnpm install
```

### 2. 初始化种子数据（首次）

```bash
cd backend && python3 seed_data.py
```

会生成 10 个示例备件（轴承、接触器、继电器等）及合成照片，并提取特征存库；同时在 `backend/test_samples/` 生成现场测试图。

### 3. 启动后端

```bash
cd backend && python3 -m uvicorn main:app --host 0.0.0.0 --port 8000
```

### 4. 启动前端

```bash
pnpm dev
```

访问 http://localhost:5173

## 测试比对

打开「物料比对识别」页面，上传 `backend/test_samples/` 中的任一现场测试图（如 `现场测试图_继电器.jpg`），系统会自动返回最相似的备件。
