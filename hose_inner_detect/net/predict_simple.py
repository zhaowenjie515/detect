"""
简化版的预测模块，用于统一接口
"""
import os
import numpy as np
from pathlib import Path

# 如果需要，可以导入您的Detect类
try:
    from net.predect import Detect
except ImportError:
    # 如果导入失败，提供备用方案
    print("警告: 无法导入net.predect.Detect类")


class SimpleYOLOPredictor:
    """
    简化的YOLO预测器，用于统一接口
    """

    def __init__(self, weights_path, config_path, device="cpu"):
        """
        初始化预测器

        Args:
            weights_path: 权重文件路径
            config_path: 配置文件路径
            device: 运行设备
        """
        self.weights_path = weights_path
        self.config_path = config_path
        self.device = device
        self.model = None

    def load_model(self):
        """加载模型"""
        try:
            # 使用您修改过的Detect类
            self.model = Detect(
                weights=self.weights_path,
                data=self.config_path,
                device=self.device
            )
            print(f"模型加载成功: {self.weights_path}")
            return True
        except Exception as e:
            print(f"模型加载失败: {e}")
            return False

    def predict_single(self, image, conf_thresh=0.3, iou_thresh=0.45):
        """
        单张图片预测

        Args:
            image: 输入图像 (numpy数组)
            conf_thresh: 置信度阈值
            iou_thresh: IOU阈值

        Returns:
            total_defects: 总缺陷数
            result_img: 标注后的图像
            detections: 检测框详细信息
            defect_counts: 12个类别的缺陷数量列表
        """
        if self.model is None:
            if not self.load_model():
                return 0, image, [], [0] * 12

        try:
            # 调用Detect类的predict方法
            total_defects, result_img, detections, defect_counts = self.model.predict(
                image=image,
                conf_thres=conf_thresh,
                iou_thres=iou_thresh,
                max_det=100,
                view_img=False
            )

            # 确保返回12个类别
            if len(defect_counts) < 12:
                defect_counts = defect_counts + [0] * (12 - len(defect_counts))

            return total_defects, result_img, detections, defect_counts[:12]

        except Exception as e:
            print(f"预测失败: {e}")
            return 0, image, [], [0] * 12


# 全局预测器实例
_global_predictor = None


def get_predictor(weights_path=None, config_path=None, device="cpu"):
    """获取全局预测器实例"""
    global _global_predictor
    if _global_predictor is None:
        if weights_path is None or config_path is None:
            raise ValueError("首次调用需要提供权重路径和配置路径")
        _global_predictor = SimpleYOLOPredictor(weights_path, config_path, device)
        _global_predictor.load_model()
    return _global_predictor


def predict_image(image, conf_thresh=0.3, iou_thresh=0.45):
    """
    快速预测单张图片

    Args:
        image: 输入图像
        conf_thresh: 置信度阈值
        iou_thresh: IOU阈值

    Returns:
        total_defects: 总缺陷数
        result_img: 标注后的图像
        detections: 检测框详细信息
        defect_counts: 12个类别的缺陷数量列表
    """
    predictor = get_predictor()
    return predictor.predict_single(image, conf_thresh, iou_thresh)


# 测试代码
if __name__ == "__main__":
    # 测试代码
    test_img = np.random.randint(0, 255, (2048, 2448, 3), dtype=np.uint8)

    # 假设的路径，需要根据实际情况修改
    weights = r"resources\net\best0.76.pt"
    config = r"resources\net\dd.yaml"

    if os.path.exists(weights) and os.path.exists(config):
        predictor = SimpleYOLOPredictor(weights, config, "cpu")
        total, img, dets, counts = predictor.predict_single(test_img)
        print(f"测试预测结果:")
        print(f"  总缺陷数: {total}")
        print(f"  各类缺陷: {counts}")
    else:
        print("测试文件不存在，请检查路径")