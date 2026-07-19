"""种子数据：生成示例备件与合成图片

为每个备件类型生成视觉上可区分的合成图片（不同颜色 + 形状 + 纹理），
让特征提取与比对功能可被真实地演示。同时保存若干"现场测试图"到
test_samples/ 目录，便于用户直接拿去测试比对功能。
"""
import io
import os
import sys
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# 让本脚本能从 backend/ 目录直接运行
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import Base, engine, SessionLocal
from models import Material, Photo
import services
from feature_extractor import extractor

IMG_SIZE = 400
random.seed(42)
np.random.seed(42)

# 备件定义：(code, name, model, category, spec, stock, threshold, location, remark, color, shape)
MATERIALS_DEF = [
    ("BRG-6205", "深沟球轴承 6205", "6205-2RS", "轴承", "25×52×15mm",
     28, 5, "A区-货架03-第2层", "电机通用轴承", (180, 180, 190), "circle"),
    ("BRG-6308", "深沟球轴承 6308", "6308-ZZ", "轴承", "40×90×23mm",
     3, 5, "A区-货架03-第1层", "大功率电机轴承", (160, 160, 175), "circle"),
    ("CTR-LC1D18", "交流接触器", "LC1D18M7", "接触器", "AC220V 18A 三极",
     15, 3, "B区-配电柜02-第4层", "施耐德系列接触器", (50, 80, 165), "rect_tall"),
    ("RLY-RX-M2", "中间继电器", "RXM2LB2BD", "继电器", "DC24V 8脚",
     8, 4, "B区-配电柜02-第2层", "8脚中间继电器", (35, 35, 45), "rect_wide"),
    ("FUS-gG-100", "快速熔断器", "gG 100A", "熔断器", "100A 500V",
     22, 6, "C区-货架01-第3层", "圆柱形快速熔断体", (200, 60, 50), "cylinder"),
    ("SEN-PT100", "温度传感器", "WZP-PT100", "传感器", "Pt100 不锈钢",
     12, 3, "C区-货架02-第1层", "铂电阻温度传感器", (200, 200, 210), "cylinder_thin"),
    ("BOL-M12-50", "高强度螺栓", "M12×50 12.9级", "紧固件", "M12 50mm",
     320, 50, "D区-料盒区-12号", "镀锌高强度螺栓", (130, 130, 140), "rect_thin"),
    ("MTR-5-5KW", "三相异步电机", "YE2-100L-4", "电机", "5.5kW 380V",
     2, 2, "E区-重型备件区-01", "5.5kW 三相电机", (60, 90, 150), "rect_round"),
    ("SWX-LX19", "行程开关", "LX19-001", "开关", "滚轮式 AC380V",
     18, 5, "B区-货架05-第3层", "滚轮式行程开关", (180, 180, 60), "rect_small"),
    ("CAP-450V", "电解电容", "CD293 450V", "电容", "450V 470uF",
     45, 10, "C区-货架04-第2层", "高压电解电容", (70, 50, 30), "cylinder_short"),
]


def _gradient_bg(color, size=IMG_SIZE):
    """生成带渐变与噪点的背景"""
    arr = np.zeros((size, size, 3), dtype=np.float32)
    for i in range(3):
        base = color[i]
        grad = np.linspace(base * 0.6, base, size, dtype=np.float32)
        arr[:, :, i] = grad[np.newaxis, :]
        # 垂直微弱渐变
        arr[:, :, i] += np.linspace(-15, 15, size, dtype=np.float32)[:, np.newaxis]
    # 噪点
    noise = np.random.normal(0, 8, arr.shape).astype(np.float32)
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)


def _add_noise(img, amount=10):
    arr = np.array(img, dtype=np.float32)
    noise = np.random.normal(0, amount, arr.shape)
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)


def _draw_label(draw, text, y=IMG_SIZE - 30, color=(240, 240, 240)):
    """在底部绘制标签条"""
    draw.rectangle([0, y - 2, IMG_SIZE, IMG_SIZE], fill=(20, 20, 25))
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 16
        )
    except Exception:
        font = ImageFont.load_default()
    draw.text((14, y + 4), text, fill=color, font=font)


def _draw_circle(img, color, label):
    draw = ImageDraw.Draw(img)
    cx, cy = IMG_SIZE // 2, IMG_SIZE // 2 - 10
    r = 130
    # 外圈
    draw.ellipse([cx-r, cy-r, cx+r, cy+r], outline=(40, 40, 45), width=4)
    draw.ellipse([cx-r+8, cy-r+8, cx+r-8, cy+r-8], fill=color, outline=(60, 60, 65), width=2)
    # 内圈/孔
    for ang in range(0, 360, 30):
        rad = np.radians(ang)
        bx, by = int(cx + 90 * np.cos(rad)), int(cy + 90 * np.sin(rad))
        draw.ellipse([bx-6, by-6, bx+6, by+6], fill=(60, 60, 70))
    # 中心
    draw.ellipse([cx-40, cy-40, cx+40, cy+40], fill=(200, 200, 210), outline=(80, 80, 85), width=2)
    draw.ellipse([cx-15, cy-15, cx+15, cy+15], fill=(40, 40, 45))
    _draw_label(draw, label)


def _draw_rect_tall(img, color, label):
    draw = ImageDraw.Draw(img)
    w, h = 200, 280
    x = (IMG_SIZE - w) // 2
    y = (IMG_SIZE - h) // 2 - 10
    # 外框
    draw.rounded_rectangle([x-3, y-3, x+w+3, y+h+3], radius=6, fill=(25, 25, 30))
    draw.rounded_rectangle([x, y, x+w, y+h], radius=5, fill=color)
    # 顶部标识
    draw.rounded_rectangle([x+10, y+10, x+w-10, y+40], radius=3, fill=(180, 130, 30))
    # 接线端子
    for i in range(3):
        ty = y + 60 + i * 35
        draw.rounded_rectangle([x+20, ty, x+w-20, ty+25], radius=3, fill=(30, 30, 35))
        draw.ellipse([x+30, ty+8, x+42, ty+20], fill=(220, 180, 60))
        draw.ellipse([x+w-42, ty+8, x+w-30, ty+20], fill=(220, 180, 60))
    _draw_label(draw, label)


def _draw_rect_wide(img, color, label):
    draw = ImageDraw.Draw(img)
    w, h = 280, 180
    x = (IMG_SIZE - w) // 2
    y = (IMG_SIZE - h) // 2 - 10
    draw.rounded_rectangle([x-3, y-3, x+w+3, y+h+3], radius=6, fill=(15, 15, 20))
    draw.rounded_rectangle([x, y, x+w, y+h], radius=5, fill=color)
    # LED 指示灯
    draw.ellipse([x+20, y+15, x+40, y+35], fill=(50, 200, 80))
    draw.ellipse([x+50, y+15, x+70, y+35], fill=(220, 60, 60))
    # 引脚
    for i in range(8):
        px = x + 30 + i * 30
        draw.rectangle([px, y+h, px+6, y+h+18], fill=(200, 200, 210))
    # 标签
    draw.rectangle([x+100, y+60, x+w-20, y+90], fill=(80, 80, 90))
    _draw_label(draw, label)


def _draw_cylinder(img, color, label):
    draw = ImageDraw.Draw(img)
    cx, cy = IMG_SIZE // 2, IMG_SIZE // 2 - 10
    w, h = 120, 240
    x, y = cx - w//2, cy - h//2
    # 圆柱主体
    draw.rounded_rectangle([x, y, x+w, y+h], radius=w//2, fill=color)
    # 顶部高光
    draw.ellipse([x, y-10, x+w, y+25], fill=_lighten(color, 40))
    # 底部
    draw.ellipse([x, y+h-15, x+w, y+h+10], fill=_darken(color, 40))
    # 接触片
    draw.rectangle([x-15, y+h//2, x+15, y+h//2+20], fill=(200, 180, 80))
    draw.rectangle([x+w-15, y+h//2, x+w+15, y+h//2+20], fill=(200, 180, 80))
    _draw_label(draw, label)


def _draw_cylinder_thin(img, color, label):
    draw = ImageDraw.Draw(img)
    cx, cy = IMG_SIZE // 2, IMG_SIZE // 2 - 10
    w, h = 40, 280
    x, y = cx - w//2, cy - h//2
    draw.rounded_rectangle([x, y, x+w, y+h], radius=w//2, fill=color)
    draw.ellipse([x, y-5, x+w, y+15], fill=_lighten(color, 30))
    # 接线
    draw.line([cx, y-5, cx, y-30], fill=(200, 200, 210), width=3)
    draw.line([cx-15, y-25, cx+15, y-25], fill=(200, 200, 210), width=3)
    _draw_label(draw, label)


def _draw_rect_thin(img, color, label):
    draw = ImageDraw.Draw(img)
    cx, cy = IMG_SIZE // 2, IMG_SIZE // 2 - 10
    # 螺栓头
    draw.ellipse([cx-35, cy-90, cx+35, cy-20], fill=_lighten(color, 20), outline=(60, 60, 65), width=2)
    draw.ellipse([cx-22, cy-77, cx+22, cy-33], fill=(80, 80, 90))
    # 螺杆
    draw.rectangle([cx-18, cy-20, cx+18, cy+120], fill=color)
    # 螺纹
    for i in range(10):
        ly = cy - 10 + i * 14
        draw.line([cx-18, ly, cx+18, ly], fill=_darken(color, 30), width=2)
    _draw_label(draw, label)


def _draw_rect_round(img, color, label):
    draw = ImageDraw.Draw(img)
    w, h = 300, 220
    x = (IMG_SIZE - w) // 2
    y = (IMG_SIZE - h) // 2 - 10
    draw.rounded_rectangle([x-3, y-3, x+w+3, y+h+3], radius=14, fill=(20, 20, 25))
    draw.rounded_rectangle([x, y, x+w, y+h], radius=12, fill=color)
    # 散热片
    for i in range(8):
        ly = y + 15 + i * 26
        draw.rectangle([x+20, ly, x+w-20, ly+15], fill=_darken(color, 25))
    # 轴
    draw.ellipse([x+w-20, y+h//2-30, x+w+30, y+h//2+30], fill=(180, 180, 190))
    _draw_label(draw, label)


def _draw_rect_small(img, color, label):
    draw = ImageDraw.Draw(img)
    w, h = 200, 150
    x = (IMG_SIZE - w) // 2
    y = (IMG_SIZE - h) // 2 - 10
    draw.rounded_rectangle([x-3, y-3, x+w+3, y+h+3], radius=6, fill=(20, 20, 25))
    draw.rounded_rectangle([x, y, x+w, y+h], radius=5, fill=color)
    # 滚轮
    draw.ellipse([x+w//2-30, y-20, x+w//2+30, y+30], fill=(60, 60, 70), outline=(200, 200, 210), width=3)
    draw.ellipse([x+w//2-8, y-5, x+w//2+8, y+15], fill=(180, 180, 190))
    _draw_label(draw, label)


def _draw_cylinder_short(img, color, label):
    draw = ImageDraw.Draw(img)
    cx, cy = IMG_SIZE // 2, IMG_SIZE // 2 - 10
    w, h = 160, 160
    x, y = cx - w//2, cy - h//2
    draw.rounded_rectangle([x, y, x+w, y+h], radius=18, fill=color)
    draw.ellipse([x, y-8, x+w, y+20], fill=_lighten(color, 35))
    draw.ellipse([x, y+h-12, x+w, y+h+10], fill=_darken(color, 30))
    # 顶部十字纹
    draw.line([cx, y+5, cx, y+15], fill=(80, 80, 90), width=4)
    draw.line([x+20, y+10, x+w-20, y+10], fill=(80, 80, 90), width=4)
    # 引脚
    draw.rectangle([cx-6, y+h, cx+6, y+h+25], fill=(200, 200, 210))
    _draw_label(draw, label)


SHAPE_DRAWERS = {
    "circle": _draw_circle,
    "rect_tall": _draw_rect_tall,
    "rect_wide": _draw_rect_wide,
    "cylinder": _draw_cylinder,
    "cylinder_thin": _draw_cylinder_thin,
    "rect_thin": _draw_rect_thin,
    "rect_round": _draw_rect_round,
    "rect_small": _draw_rect_small,
    "cylinder_short": _draw_cylinder_short,
}


def _lighten(color, n=30):
    return tuple(min(255, c + n) for c in color)


def _darken(color, n=30):
    return tuple(max(0, c - n) for c in color)


def _make_image(color, shape, label, variant=0):
    """合成一张备件图片"""
    img = _gradient_bg(color)
    drawer = SHAPE_DRAWERS[shape]
    drawer(img, color, label)
    # 变体：模拟不同拍摄角度/光照
    if variant == 1:
        img = ImageEnhance_brightness(img, 1.2)
    elif variant == 2:
        img = ImageEnhance_brightness(img, 0.85)
        img = img.rotate(8, fillcolor=(30, 30, 35))
    img = _add_noise(img, amount=6 + variant * 4)
    return img


def ImageEnhance_brightness(img, factor):
    """简单亮度调整"""
    arr = np.array(img, dtype=np.float32)
    arr = np.clip(arr * factor, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)


def img_to_bytes(img, fmt="JPEG"):
    buf = io.BytesIO()
    img.save(buf, format=fmt, quality=88)
    return buf.getvalue()


def seed():
    print(">>> 初始化数据库表")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    test_sample_dir = os.path.join(os.path.dirname(__file__), "test_samples")
    os.makedirs(test_sample_dir, exist_ok=True)

    print(f">>> 生成 {len(MATERIALS_DEF)} 个备件及其合成图片")
    for i, (code, name, model, category, spec, stock, thr, loc, remark, color, shape) in enumerate(MATERIALS_DEF):
        material = Material(
            code=code, name=name, model=model, category=category,
            specification=spec, stock_quantity=stock, low_stock_threshold=thr,
            location=loc, remark=remark,
        )
        db.add(material)
        db.commit()
        db.refresh(material)
        # 生成 2-3 张图片
        n_photos = random.randint(2, 3)
        for v in range(n_photos):
            img = _make_image(color, shape, code, variant=v)
            data = img_to_bytes(img)
            fname = f"{code.replace('/', '_')}_v{v}.jpg"
            # 存一张测试样本（第一个变体）
            if v == 0:
                img.save(os.path.join(test_sample_dir, fname))
            services.upload_photo(db, material.id, data, fname)
        print(f"  [{i+1}/{len(MATERIALS_DEF)}] {code} {name} -> {n_photos} 张图片")

    # 额外保存一张"现场测试图"（带较强噪点 + 旋转），用来演示比对
    print(">>> 生成现场测试图")
    sample = MATERIALS_DEF[0]  # 用第一个备件做测试
    code, name, _, _, _, _, _, _, _, color, shape = sample
    img = _make_image(color, shape, code + " (现场)", variant=2)
    img = img.rotate(-12, fillcolor=(40, 40, 45))
    img = _add_noise(img, amount=14)
    img.save(os.path.join(test_sample_dir, "现场测试图_轴承.jpg"))
    print(f"  现场测试图已保存: {test_sample_dir}/现场测试图_轴承.jpg")

    sample2 = MATERIALS_DEF[3]
    code2 = sample2[0]
    img2 = _make_image(sample2[9], sample2[10], code2 + " (现场)", variant=1)
    img2 = _add_noise(img2, amount=12)
    img2.save(os.path.join(test_sample_dir, "现场测试图_继电器.jpg"))

    db.close()
    print(">>> 种子数据生成完成")


if __name__ == "__main__":
    seed()
