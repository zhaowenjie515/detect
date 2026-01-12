from pathlib import Path
import cv2
import random
import numpy as np


# ================= 工具函数 =================
def irregular_mask(h, w, n_cells=50, feather=7, seed=None):
    """生成不规则分块mask (Voronoi近似)"""
    if seed is not None:
        np.random.seed(seed)
    pts = np.random.randint(0, min(h, w), (n_cells, 2))
    yy, xx = np.mgrid[0:h, 0:w]
    grid = np.stack([yy, xx], axis=-1).reshape(-1, 2)
    d = ((grid[:, None, :] - pts[None, :, :]) ** 2).sum(-1)
    seg = d.argmin(1).reshape(h, w)
    keep_ids = np.random.choice(np.unique(seg), size=max(3, n_cells // 4), replace=False)
    m = np.isin(seg, keep_ids).astype(np.uint8) * 255
    if feather > 0:
        m = cv2.GaussianBlur(m, (0, 0), feather)
    m = m.astype(np.float32) / 255.0
    return m


# ================= 缺陷生成器 =================
def mosaic_whitish_beige_defect(img, seed=None):
    """不规则米黄色马赛克斑"""
    h, w = img.shape[:2]
    m = irregular_mask(h, w, n_cells=80, feather=9, seed=seed)[..., None]

    # 局部像素化
    small = cv2.resize(img, (max(1, w // 4), max(1, h // 4)), interpolation=cv2.INTER_AREA)
    pix = cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST)

    # 偏米白
    beige = np.array([5, 2, 15], np.float32)
    pix = pix.astype(np.float32)
    pix = pix * 0.8 + beige * 0.2

    out = img.astype(np.float32) * (1 - m) + pix * m
    return np.clip(out, 0, 255).astype(np.uint8), (m[..., 0] * 255).astype(np.uint8)


def stain_defect(img, seed=None):
    """局部大块污渍"""
    if seed is not None:
        random.seed(seed)
        np.random.seed(seed)

    h, w = img.shape[:2]

    # 1. 随机选一个中心点和半径
    cx, cy = np.random.randint(w // 4, 3 * w // 4), np.random.randint(h // 4, 3 * h // 4)
    rx, ry = np.random.randint(w // 6, w // 3), np.random.randint(h // 6, h // 3)  # 椭圆半径

    # 2. 生成椭圆mask
    mask = np.zeros((h, w), np.uint8)
    cv2.ellipse(mask, (cx, cy), (rx, ry), angle=np.random.randint(0, 180), startAngle=0, endAngle=360, color=255, thickness=-1)

    # 羽化一下边缘，让过渡更自然
    mask = cv2.GaussianBlur(mask, (0, 0), sigmaX=25, sigmaY=25)
    mask_f = mask.astype(np.float32) / 255.0
    mask_f = mask_f[..., None]  # HxWx1

    # 3. 污渍效果：偏棕+变暗
    target_color = np.array([5, 2, 15], np.float32)  # 深灰棕
    stain = img.astype(np.float32) * 0.6 + target_color * 0.4
    stain = cv2.GaussianBlur(stain, (21, 21), 15)  # 模糊模拟涂抹

    # 4. 融合
    out = img.astype(np.float32) * (1 - mask_f) + stain * mask_f

    return np.clip(out, 0, 255).astype(np.uint8), mask


# def scratch_defect(img, n_strokes=3, seed=None):
#     """划痕"""
#     if seed is not None:
#         random.seed(seed)
#     h, w = img.shape[:2]
#     canvas = np.zeros((h, w), np.float32)

#     for _ in range(n_strokes):
#         pts = np.stack([np.random.randint(0, w, 3), np.random.randint(0, h, 3)], axis=1).astype(np.float32)
#         t = np.linspace(0, 1, 400)[:, None]
#         p = (1 - t) ** 2 * pts[0] + 2 * (1 - t) * t * pts[1] + t**2 * pts[2]
#         p = np.clip(p, [0, 0], [w - 1, h - 1]).astype(np.int32)
#         for x, y in p:
#             cv2.circle(canvas, (x, y), 1, 1, -1)
#     cv2.imshow("canvas", canvas)
#     cv2.waitKey(0)
#     canvas = cv2.GaussianBlur(canvas, (0, 0), 1.2)
#     mask = canvas / (canvas.max() + 1e-6)
#     mask = mask[..., None]

#     hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
#     v = hsv[..., 2] / 255.0
#     v = np.clip(v * (1 - 0.3 * mask[..., 0]) + 1.0 * mask[..., 0], 0, 1)
#     hsv[..., 2] = v * 255.0
#     out = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)

#     return out, (mask[..., 0] * 255).astype(np.uint8)


def scratch_defect(img, n_strokes=3, seed=None, material="metal", scratch_color=None, intensity=0.7):
    """
    生成物理真实的彩色划痕
    :param material: 材质类型 ('metal'/ 'plastic'/ 'glass'/ 'paint')
    :param scratch_color: 自定义BGR颜色 (如 [0,200,200] 青铜色)
    :param intensity: 划痕明显程度 (0.1~1.0)
    """
    # if seed is not None:
    #     np.random.seed(seed)

    h, w = img.shape[:2]
    canvas = np.zeros((h, w), np.float32)

    # 1. 生成划痕路径 (保留您的原有算法)
    for _ in range(n_strokes):
        pts = np.stack([np.random.randint(0, w, 3), np.random.randint(0, h, 3)], axis=1).astype(np.float32)
        t = np.linspace(0, 1, 400)[:, None]
        p = (1 - t) ** 2 * pts[0] + 2 * (1 - t) * t * pts[1] + t**2 * pts[2]
        p = np.clip(p, [0, 0], [w - 1, h - 1]).astype(np.int32)
        for x, y in p:
            cv2.circle(canvas, (x, y), 1, 1, -1)

    # 2. 模糊处理
    canvas = cv2.GaussianBlur(canvas, (0, 0), sigmaX=1.2)
    mask = canvas[..., None]  # 转为[h,w,1]

    # 3. 材质颜色处理
    if scratch_color is not None:
        # 自定义颜色模式
        color_bgr = np.array(scratch_color, dtype=np.float32) / 255.0
    else:
        # 随机颜色
        color_bgr = np.random.uniform(0, 1.0, 3)

        # 材质物理模式
        # if material == "metal":
        #     color_bgr = np.array([0.95, 0.95, 0.97])  # 银白色
        # elif material == "plastic":
        #     color_bgr = np.array([0.8, 0.9, 0.85])  # 青白色
        # elif material == "glass":
        #     color_bgr = np.array([0.92, 0.95, 0.98])  # 高光银
        # elif material == "paint":
        #     color_bgr = np.array([0.2, 0.3, 0.6])  # 模拟底漆
        # else:
        #     color_bgr = np.array([1.0, 1.0, 1.0])  # 默认白色

    # 4. 颜色混合 (物理混合模型)
    img_float = img.astype(np.float32) / 255.0
    scratch_area = mask * intensity
    background_area = 1.0 - scratch_area

    # 混合公式：划痕颜色 + 基底保留色
    out = color_bgr * scratch_area + img_float * background_area  # 划痕颜色分量  # 基底保留分量

    return (out * 255).astype(np.uint8), (mask * 255).astype(np.uint8)


# ================= 主调度函数 =================
def add_random_defect(img, prob=1.0, seed=None):
    """随机添加划痕、污渍或马赛克斑"""
    if random.random() > prob:
        return img, np.zeros(img.shape[:2], np.uint8)

    defect_type = random.choice(["scratch", "stain", "mosaic"])

    if defect_type == "scratch":
        return scratch_defect(img, seed=seed)
    elif defect_type == "stain":
        return stain_defect(img, seed=seed)
    else:
        return mosaic_whitish_beige_defect(img, seed=seed)


# ================= 批量处理 =================
def process_folder(input_dir, output_dir, prob=1.0, seed=None):

    # os.makedirs(os.path.join(output_dir, "defect"), exist_ok=True)
    # os.makedirs(os.path.join(output_dir, "mask"), exist_ok=True)

    img_list = list(Path(input_dir).glob("*.jpg"))

    for i, file in enumerate(img_list[:20]):
        img = cv2.imread(str(file))

        out, _ = add_random_defect(img, prob=prob, seed=(seed + i if seed else None))

        # out_path = os.path.join(output_dir, "defect", fname)
        # mask_path = os.path.join(output_dir, "mask", os.path.splitext(fname)[0] + "_mask.png")

        cv2.imwrite(f"{output_dir}/{file.name}", out)
        # cv2.imwrite(str(file), out)
        # cv2.imwrite(mask_path, mask)

        # print(f"[{i+1}/{len(img_list)}] 处理完成: {fname}")


# ================= 示例调用 =================

if __name__ == "__main__":
    input_dir = r"E:\yjlg\lm\0902\ngs"  # 输入商品图文件夹
    output_dir = r"E:\yjlg\lm\0902\abnormal"  # 输出文件夹
    process_folder(input_dir, output_dir, prob=1.0, seed=42)
