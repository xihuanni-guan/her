"""图像特征提取核心模块

多特征融合方案：
- HSV 颜色直方图 (64 维)：捕获颜色分布
- HOG 方向梯度直方图 (81 维)：捕获形状与边缘
- LBP 局部二值模式 (26 维)：捕获纹理
- 全局统计特征 (8 维)：均值/方差等

总维度约 179，L2 归一化后存储。比对使用余弦相似度。
"""
from __future__ import annotations

import json
from typing import Iterable

import cv2
import numpy as np
from skimage.feature import hog, local_binary_pattern


class FeatureExtractor:
    IMG_SIZE = 256
    GRAY_SMALL = 72  # HOG 输入尺寸 (24*3)
    LBP_P = 24
    LBP_R = 3

    def extract_from_bytes(self, image_bytes: bytes) -> list[float]:
        """从图片字节流提取归一化特征向量"""
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError("无法解码图片数据")
        return self.extract_from_array(img)

    def extract_from_path(self, path: str) -> list[float]:
        """从图片文件路径提取特征向量"""
        img = cv2.imread(path, cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError(f"无法读取图片: {path}")
        return self.extract_from_array(img)

    def extract_from_array(self, img: np.ndarray) -> list[float]:
        """从 BGR 图像数组提取特征向量"""
        img = cv2.resize(img, (self.IMG_SIZE, self.IMG_SIZE))

        # 1. HSV 颜色直方图 (16*4 = 64 维)
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        hist = cv2.calcHist([hsv], [0, 1], None, [16, 4], [0, 180, 0, 256])
        cv2.normalize(hist, hist, 0, 1, cv2.NORM_MINMAX)
        color_feat = hist.flatten().astype(np.float32)

        # 2. HOG 特征 (3*3*9 = 81 维)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        gray_small = cv2.resize(gray, (self.GRAY_SMALL, self.GRAY_SMALL))
        hog_feat = hog(
            gray_small,
            orientations=9,
            pixels_per_cell=(24, 24),
            cells_per_block=(1, 1),
            block_norm="L2-Hys",
            feature_vector=True,
        ).astype(np.float32)

        # 3. LBP 纹理直方图 (26 维: P+2=26)
        lbp = local_binary_pattern(gray, P=self.LBP_P, R=self.LBP_R, method="uniform")
        hist_lbp, _ = np.histogram(
            lbp.ravel(), bins=range(self.LBP_P + 3), density=True
        )
        hist_lbp = hist_lbp.astype(np.float32)

        # 4. 全局统计特征 (8 维)
        mean_b, mean_g, mean_r = img.mean(axis=(0, 1))
        std_b, std_g, std_r = img.std(axis=(0, 1))
        gray_mean = float(gray.mean())
        gray_std = float(gray.std())
        stats_feat = np.array(
            [
                mean_b / 255.0,
                mean_g / 255.0,
                mean_r / 255.0,
                std_b / 128.0,
                std_g / 128.0,
                std_r / 128.0,
                gray_mean / 255.0,
                gray_std / 128.0,
            ],
            dtype=np.float32,
        )

        # 拼接并 L2 归一化
        feature = np.concatenate([color_feat, hog_feat, hist_lbp, stats_feat])
        feature = self._l2_normalize(feature)
        return feature.tolist()

    @staticmethod
    def _l2_normalize(vec: np.ndarray) -> np.ndarray:
        norm = np.linalg.norm(vec)
        if norm > 1e-8:
            return vec / norm
        return vec

    @staticmethod
    def cosine_similarity(v1: list[float], v2: list[float]) -> float:
        """计算两个特征向量的余弦相似度，返回 [0, 1] 区间值"""
        a = np.asarray(v1, dtype=np.float32)
        b = np.asarray(v2, dtype=np.float32)
        na = float(np.linalg.norm(a))
        nb = float(np.linalg.norm(b))
        if na < 1e-8 or nb < 1e-8:
            return 0.0
        # 余弦相似度原始范围 [-1, 1]，映射到 [0, 1]
        cos = float(np.dot(a, b) / (na * nb))
        return (cos + 1.0) / 2.0

    @staticmethod
    def batch_cosine_similarity(
        query: list[float], candidates: Iterable[tuple[int, list[float]]]
    ) -> list[tuple[int, float]]:
        """批量计算相似度

        candidates: [(photo_id, feature_vector), ...]
        返回: [(photo_id, score), ...] 按相似度降序
        """
        query_arr = np.asarray(query, dtype=np.float32)
        q_norm = float(np.linalg.norm(query_arr))
        if q_norm < 1e-8:
            return []
        results: list[tuple[int, float]] = []
        for photo_id, feat in candidates:
            arr = np.asarray(feat, dtype=np.float32)
            a_norm = float(np.linalg.norm(arr))
            if a_norm < 1e-8:
                results.append((photo_id, 0.0))
                continue
            cos = float(np.dot(query_arr, arr) / (q_norm * a_norm))
            score = (cos + 1.0) / 2.0
            results.append((photo_id, score))
        results.sort(key=lambda x: x[1], reverse=True)
        return results

    @staticmethod
    def serialize(vector: list[float]) -> str:
        return json.dumps(vector)

    @staticmethod
    def deserialize(text: str | None) -> list[float] | None:
        if not text:
            return None
        return json.loads(text)


# 全局单例
extractor = FeatureExtractor()
