import os
import sys
import torch

# 获取当前文件的绝对路径
current_file = __file__
# 获取项目根目录路径（向上三级）
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(current_file))))
# 将项目根目录添加到Python路径
sys.path.insert(0, project_root)

os.environ["TRUST_REMOTE_CODE"] = "1"
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from enum import Enum
from multiprocessing import Process, Queue
from multiprocessing.connection import Connection
from pathlib import Path

import utils.my_log as myLog
from core.services.detect_result import RESULTTYPE, DetectResult

# 移除detect.py的依赖，直接使用predict的逻辑
from db.product_config import ProductConfig
from net.predict import YOLODefectPredictor  # 使用修改后的预测类

import logging

# 设置日志级别为 ERROR，屏蔽 WARNING 及以下
logging.basicConfig(level=logging.ERROR)


class DETECTMSG(Enum):
    START_DETECT = b"\x00"
    DETECT_PARAMS = b"\x01"
    VERIFY_DETECT = b"\x02"
    INIT_ANOMALIB = b"\x03"  # 保留但不使用


class DetectWorker(Process):
    """
    检测进程（适配detect_val_random_image方法）
    """

    def __init__(self, receive_queue: Queue = None, send_pipe: Connection = None):
        super(DetectWorker, self).__init__()
        self.product_id = None
        self.resolution = None
        self.receive_queue = receive_queue
        self.send_pipe = send_pipe
        self.detect_param: ProductConfig = None

        # 检测模型（新增用户参数接收）
        self.detect_model = None
        self.area_threshold = 10  # 默认小面积阈值
        self.include_baixian = True  # 默认包含白线
        self.img_count = 3  # 默认检测图片数
        self.conf_threshold = 0.4  # 默认置信度阈值

        self.pool = None
        self.daemon = True
        self._going = True

    def run(self):
        myLog.info("检测服务初始化...")

        # 初始化YOLO模型（使用用户指定的参数）
        self.detect_model = YOLODefectPredictor(
            model_path=r"D:\deeplearning\can_surface_defect-master_2\net\best0.76.pt",
            area_threshold=self.area_threshold,
            include_baixian=self.include_baixian,
            img_count=self.img_count,
            conf_thresh=self.conf_threshold
        )

        self.send_pipe.send((DetectResult(value=True, type=RESULTTYPE.INIT)))
        self.pool = ThreadPoolExecutor(max_workers=4)
        self.work()

    def work(self):
        while self._going:
            try:
                msg = self.receive_queue.get()
                msg_type = msg.get("type")
                if msg_type == DETECTMSG.START_DETECT:
                    # 修改：接收image_index并传递给_detect
                    image_index = msg.get("image_index", 1)
                    self.pool.submit(self._detect, image_index=image_index)
                elif msg_type == DETECTMSG.DETECT_PARAMS:
                    # 接收用户自定义参数
                    self.detect_param = msg.get("detect_param")
                    self.product_id = msg.get("product_id")
                    self.resolution = msg.get("resolution")

                    # 更新模型参数（从检测参数中提取用户指定的参数）
                    if hasattr(self.detect_param, 'area_threshold'):
                        self.area_threshold = self.detect_param.area_threshold
                    if hasattr(self.detect_param, 'include_baixian'):
                        self.include_baixian = self.detect_param.include_baixian
                    if hasattr(self.detect_param, 'img_count'):
                        self.img_count = self.detect_param.img_count
                    if hasattr(self.detect_param, 'conf_threshold'):
                        self.conf_threshold = self.detect_param.conf_threshold

                    # 重新初始化模型（应用新参数）
                    self.detect_model = YOLODefectPredictor(
                        model_path=r"D:\deeplearning\can_surface_defect-master_2\net\best0.76.pt",
                        area_threshold=self.area_threshold,
                        include_baixian=self.include_baixian,
                        img_count=self.img_count,
                        conf_thresh=self.conf_threshold
                    )

                    # mm转像素（保留原有逻辑）
                    res_decimal = Decimal(str(self.resolution))
                    self.detect_param.sb_area = round(float(self.detect_param.sb_area / res_decimal), 2)
                    self.detect_param.zy_sb_area = round(float(self.detect_param.zy_sb_area / res_decimal), 2)
                    self.detect_param.hh_length = round(float(self.detect_param.hh_length / res_decimal), 2)
                elif msg_type == DETECTMSG.VERIFY_DETECT:
                    # 验证检测：复用逻辑
                    img_buff = msg.get("image_buff")
                    detect_param: ProductConfig = msg.get("detect_param")
                    res_decimal = Decimal(str(self.resolution))
                    detect_param.sb_area = round(float(detect_param.sb_area / res_decimal), 2)
                    detect_param.zy_sb_area = round(float(detect_param.zy_sb_area / res_decimal), 2)
                    detect_param.hh_length = round(float(detect_param.hh_length / res_decimal), 2)
                    self.pool.submit(self._detect)
                elif msg_type == DETECTMSG.INIT_ANOMALIB:
                    pass
            except Exception as err:
                myLog.error(f"检测异常", exc_info=err)

    def _detect(self, image_index=1, verify=False):
        """
        核心检测逻辑：调用detect_val_random_image，适配DetectResult返回格式
        """
        myLog.debug(f"开始检测\tindex={image_index}")
        try:
            # 调用核心检测方法
            total_defect_count, total_defect_areas, ng_nums, _, _, _, _, _, _, _, _, _, _, select_count = self.detect_model.detect_val_random_image()

            # 判定NG：有缺陷则为异常（1），无则正常（0）
            NG = 1 if sum(total_defect_count) > 0 else 0

            # 构造返回结果（适配原有DetectResult格式）
            result = DetectResult(
                result=NG,  # 0=正常，1=异常
                img=None,  # 若需要返回标注图，可从detect_val_random_image的保存路径读取
                ori=None,  # 原始图同理
                det={
                    "total_defects": sum(total_defect_count),
                    "defect_counts": total_defect_count,
                    "defect_areas": total_defect_areas,
                    "ng_nums": ng_nums,
                    "selected_images": select_count
                },
                nums=total_defect_count,  # 12类缺陷数量
                index=image_index,
                type=RESULTTYPE.VERIFY if verify else RESULTTYPE.RESULT
            )

            # 发送检测结果
            self.send_pipe.send(result)
            myLog.debug(f'检测结束\tindex={image_index}\t{"NG" if NG > 0 else "Ok"}\n')

        except Exception as err:
            myLog.error(f"识别异常, {err}", exc_info=err)
            # 异常时返回默认结果
            self.send_pipe.send((
                DetectResult(
                    result=0,
                    img=None,
                    ori=None,
                    det=None,
                    nums=[0] * 12,
                    index=image_index,
                    type=RESULTTYPE.VERIFY if verify else RESULTTYPE.RESULT
                )
            ))

    def terminate(self) -> None:
        myLog.info("停止检测服务...")
        self._going = False
        if self.is_alive():
            super().terminate()