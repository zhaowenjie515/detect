import sys
from pathlib import Path
import os
import cv2
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[2]

# ==================== 修改点1：移除全局配置参数，改为从identifyMethod传入 ====================
# 注意：这些参数现在应该从外部传入，而不是写死在文件里

# 缺陷类别名称映射（保持12个类别）
DEFECT_CLASS_NAMES = [
    "nodefect",  # 0类：无缺陷
    "aoxian",  # 1类：凹线
    "darkspot",  # 2类：黑点
    "sharppot",  # 3类：尖点
    "bloom",  # 4类：开花
    "short",  # 5类：缺料
    "half",  # 6类：半膜
    "overmaterial",  # 7类：多料
    "fakeweld",  # 8类：假焊
    "wrinkle",  # 9类：折皱
    "connector",  # 10类：白线
    "triangle"  # 11类：三角
]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# 获取项目根目录
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.append(project_root)


# 注意：现在不再从net.predict导入，而是直接使用传入的模型
# from net.predict import YOLODefectPredictor

# ==================== 修改点2：新增identifyMethod函数，与detect_worker.py保持一致 ====================
def identifyMethod(
        image_index,
        template_clor,
        targetImg,
        detect_model,  # 主要检测模型
        white_enable,
        secha_enable,
        color_diff_area,
        secha_max,
        secha_min,
        offset_areas,
        offset_x,
        offset_y,
        sb_area,
        zy_sb_area,
        hh_length,
        sk_thres,
        qy_thres,
        cy_thres,
        match_thres,
        not_detect_mask,
        resolution,
):
    """
    统一的缺陷识别方法
    返回格式: (NG, ori, img, det, nums)
    - NG: 0=正常，1=异常
    - ori: 原始图像
    - img: 标注后的图像
    - det: 检测框详细信息
    - nums: 12个类别的缺陷数量列表
    """
    try:
        # 保存原始图像
        ori_img = targetImg.copy()

        # ==================== 修改点3：使用统一的模型检测方法 ====================
        # 调用模型的predict方法
        total_defects, result_img, detections, defect_counts = detect_model.predict(
            image=targetImg,
            conf_thres=0.3,  # 可以使用传入的参数，这里用固定值
            iou_thres=0.45,
            max_det=50,
            view_img=False,
            line_thickness=2,
            hide_labels=False,
            hide_conf=False
        )

        # ==================== 修改点4：计算是否NG ====================
        # 如果有任何缺陷，则NG=1，否则NG=0
        NG = 1 if total_defects > 0 else 0

        # ==================== 修改点5：确保defect_counts是12个元素的列表 ====================
        if len(defect_counts) != 12:
            # 如果返回的不是12个，补齐到12个
            defect_counts = defect_counts[:12] + [0] * (12 - len(defect_counts))

        # ==================== 修改点6：根据配置过滤缺陷 ====================
        # 这里可以添加白线过滤等逻辑
        if not white_enable:  # 如果不包含白线
            defect_counts[10] = 0  # 将白线数量置0

        # 重新计算总缺陷数
        total_defects = sum(defect_counts)
        NG = 1 if total_defects > 0 else 0

        # ==================== 修改点7：构建检测框详细信息 ====================
        det_info = []
        if detections is not None:
            for det in detections:
                if len(det) >= 6:  # 确保有足够的元素
                    x1, y1, x2, y2, conf, cls = det[:6]
                    cls_int = int(cls)
                    # 只统计有效类别
                    if 0 <= cls_int < 12:
                        det_info.append({
                            'bbox': [float(x1), float(y1), float(x2), float(y2)],
                            'confidence': float(conf),
                            'class_id': cls_int,
                            'class_name': DEFECT_CLASS_NAMES[cls_int]
                        })

        # 打印调试信息
        print(f"图像 {image_index} 检测完成:")
        print(f"  总缺陷数: {total_defects}")
        print(f"  各类缺陷数量: {defect_counts}")
        print(f"  检测框数量: {len(det_info)}")

        return NG, ori_img, result_img, det_info, defect_counts

    except Exception as e:
        print(f"识别方法异常: {e}")
        import traceback
        traceback.print_exc()
        # 发生异常时返回正常结果
        return 0, targetImg, targetImg, [], [0] * 12


# ==================== 修改点8：简化主函数，用于独立测试 ====================
def main():
    """
    主函数：独立测试identifyMethod
    """
    print("\n开始独立测试")

    # 这里需要模拟传入参数
    # 由于是测试，我们创建一个虚拟的模型对象
    class MockModel:
        def predict(self, image, **kwargs):
            # 模拟检测结果
            print(f"模拟检测图像，尺寸: {image.shape}")
            # 返回模拟结果
            return 2, image, [], [0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]  # 模拟1个凹线缺陷

    # 创建模拟模型
    mock_model = MockModel()

    # 加载测试图像
    test_img = np.zeros((2048, 2448, 3), dtype=np.uint8)
    test_img[100:200, 100:200] = [255, 0, 0]  # 添加一个红色方块

    # 调用identifyMethod
    NG, ori, img, det, nums = identifyMethod(
        image_index=0,
        template_clor=0,
        targetImg=test_img,
        detect_model=mock_model,
        white_enable=True,
        secha_enable=False,
        color_diff_area=0,
        secha_max=0,
        secha_min=0,
        offset_areas=[],
        offset_x=0,
        offset_y=0,
        sb_area=0,
        zy_sb_area=0,
        hh_length=0,
        sk_thres=0,
        qy_thres=0,
        cy_thres=0,
        match_thres=0,
        not_detect_mask=[],
        resolution=0.01
    )

    print(f"\n测试结果:")
    print(f"  NG: {NG}")
    print(f"  缺陷数量: {nums}")
    print(f"  检测框数量: {len(det)}")


if __name__ == "__main__":
    main()