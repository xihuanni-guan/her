# 仓库物料比对识别系统 技术架构文档

## 1. 架构设计

系统采用前后端分离架构：Vue 3 前端通过 REST API 调用 FastAPI 后端；后端负责备件库 CRUD、图像特征提取与相似度比对；图像特征向量和元数据持久化到 SQLite，照片文件存储在本地文件系统。

```mermaid
flowchart TB
    subgraph Frontend["前端 Vue 3 + Element Plus"]
        UI["页面与组件"]
    end
    subgraph Backend["后端 FastAPI"]
        API["API 路由层"]
        SVC["业务服务层"]
        FEAT["特征提取模块 OpenCV/NumPy/scikit-image"]
        REPO["数据访问层 SQLAlchemy"]
    end
    subgraph Storage["存储层"]
        DB[("SQLite 备件/照片元数据")]
        FS["本地文件系统 images/"]
    end
    UI -->|HTTP REST| API
    API --> SVC
    SVC --> FEAT
    SVC --> REPO
    REPO --> DB
    SVC --> FS
```

## 2. 技术说明

- **前端**：Vue@3 + Element Plus + Vite + Vue Router + Pinia + Axios
- **后端**：Python 3.10+ + FastAPI + Uvicorn + SQLAlchemy 2.x + Pydantic v2
- **特征提取**：OpenCV（颜色直方图 + ORB 关键点）+ scikit-image（HOG + LBP）+ NumPy（向量归一化与拼接）
- **数据库**：SQLite（轻量、零配置，适合单机部署）
- **图像存储**：本地文件系统 `backend/uploads/`
- **跨域**：FastAPI CORSMiddleware 允许前端来源

### 2.1 特征提取策略

采用传统计算机视觉多特征融合方案（无需下载预训练模型权重，轻量快速）：

| 特征类型 | 维度 | 作用 |
|----------|------|------|
| HSV 颜色直方图 | 64 (H16×S4) | 捕获颜色分布 |
| 灰度 HOG | 81 (9×9) | 捕获形状与边缘 |
| LBP 直方图 | 26 | 捕获纹理 |
| 全局统计 | 8 | 均值/方差/偏度等 |

每张图片统一 resize 至 256×256 后提取，得到约 179 维归一化特征向量，序列化为 JSON 字符串存入 SQLite。比对时计算余弦相似度（cosine similarity）。

## 3. 路由定义（前端）

| 路由 | 用途 |
|------|------|
| `/` | 仪表盘 |
| `/materials` | 备件库管理（列表） |
| `/materials/:id` | 备件详情 |
| `/compare` | 物料比对识别 |

## 4. API 定义

### 4.1 备件库 API

```
GET    /api/materials                 列表查询（支持 search/category/low_stock/分页）
GET    /api/materials/{id}            单个详情
POST   /api/materials                 新增（含基本信息）
PUT    /api/materials/{id}            更新
DELETE /api/materials/{id}            删除（连带照片与文件）

POST   /api/materials/{id}/photos     上传照片（multipart，自动提取特征）
DELETE /api/materials/{material_id}/photos/{photo_id}  删除单张照片
PATCH  /api/materials/{id}/photos/{photo_id}/primary   设为主图
```

### 4.2 比对 API

```
POST /api/compare          上传现场图片，返回 Top-N 相似备件
     请求: multipart/form-data  file, top_k(默认5), min_score(默认0.1)
     响应: [{ material, photo_url, score }]
GET  /api/compare/history  最近比对记录
```

### 4.3 统计 API

```
GET /api/stats  返回总备件数/总照片数/低库存数/分类分布/最近比对
```

### 4.4 响应数据结构

```typescript
interface Material {
  id: number;
  code: string;
  name: string;
  model: string;
  category: string;
  specification: string;
  stock_quantity: number;
  low_stock_threshold: number;
  location: string;
  remark: string;
  created_at: string;
  updated_at: string;
  photos: MaterialPhoto[];
}

interface MaterialPhoto {
  id: number;
  material_id: number;
  filename: string;
  url: string;
  is_primary: boolean;
  created_at: string;
}

interface CompareResult {
  material: Material;
  photo_url: string;
  score: number;  // 0.0 ~ 1.0
}
```

## 5. 服务器架构图

```mermaid
flowchart LR
    C["Router 控制器"] --> S["Service 业务"]
    S --> FE["FeatureExtractor 特征提取"]
    S --> R["Repository 数据访问"]
    R --> M["ORM Model"]
    M --> DB[("SQLite")]
    S --> FS["FileStorage 文件存储"]
```

后端目录结构：
```
backend/
├── main.py              # FastAPI 应用入口 + CORS + 静态资源
├── config.py            # 配置（数据库/上传路径/阈值）
├── database.py          # SQLAlchemy 引擎与 Session
├── models.py            # ORM 模型
├── schemas.py           # Pydantic 模型
├── feature_extractor.py # 图像特征提取核心
├── services.py          # 业务逻辑层
├── routers/
│   ├── materials.py     # 备件库路由
│   ├── compare.py       # 比对路由
│   └── stats.py         # 统计路由
├── uploads/             # 上传图片存储
└── requirements.txt
```

## 6. 数据模型

### 6.1 ER 图

```mermaid
erDiagram
    MATERIAL ||--o{ PHOTO : has
    MATERIAL ||--o{ COMPARE_LOG : "match result"
    MATERIAL {
        int id PK
        string code UK
        string name
        string model
        string category
        string specification
        int stock_quantity
        int low_stock_threshold
        string location
        string remark
        datetime created_at
        datetime updated_at
    }
    PHOTO {
        int id PK
        int material_id FK
        string filename
        string is_primary
        text feature_vector
        datetime created_at
    }
    COMPARE_LOG {
        int id PK
        string uploaded_filename
        int matched_material_id FK
        float score
        datetime created_at
    }
```

### 6.2 DDL（SQLite + SQLAlchemy 自动建表，参考定义）

```sql
CREATE TABLE materials (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    model TEXT DEFAULT '',
    category TEXT DEFAULT '',
    specification TEXT DEFAULT '',
    stock_quantity INTEGER NOT NULL DEFAULT 0,
    low_stock_threshold INTEGER NOT NULL DEFAULT 5,
    location TEXT DEFAULT '',
    remark TEXT DEFAULT '',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE photos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    material_id INTEGER NOT NULL,
    filename TEXT NOT NULL,
    is_primary BOOLEAN DEFAULT 0,
    feature_vector TEXT,           -- JSON 序列化的归一化特征向量
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (material_id) REFERENCES materials(id) ON DELETE CASCADE
);

CREATE TABLE compare_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    uploaded_filename TEXT NOT NULL,
    matched_material_id INTEGER,
    score REAL NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (matched_material_id) REFERENCES materials(id) ON DELETE SET NULL
);

CREATE INDEX idx_photos_material_id ON photos(material_id);
CREATE INDEX idx_materials_category ON materials(category);
CREATE INDEX idx_materials_code ON materials(code);
```
