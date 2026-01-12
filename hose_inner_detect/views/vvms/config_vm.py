from decimal import Decimal
import json
from pathlib import Path

import cv2
from PySide6.QtCore import QDateTime
import numpy as np

from config.config import SYS_SAVE_TEMPLATE_FOLDER
from core.proxy.proxy_obj import ProxyObj
from core.services.db_service import DBService
from core.services.detect_service import DetectServiceSingleton
from core.services.plc_service import PLCServiceSingleton
from core.workers.detect_worker import DETECTMSG
from core.workers.plc_worker import PLC_RECIVE_MSG_TYPE
from db.models import Product
from db.product_config import CameraConfig, ProductConfig
from views.vvms.base_vm import BaseViewModel


class ConfigViewModel(BaseViewModel):
    _instance = None
    _initialized = False

    def __init__(
        self,
        verify=False,
        product_id=None,
        cameraConfig: CameraConfig = None,
    ) -> None:
        super().__init__()

        self._detect_service = DetectServiceSingleton().service
        self._plc_service = PLCServiceSingleton().service

        self.verify = verify
        self.product_id = product_id
        self.cameraConfig = cameraConfig
        self._current_product: Product = None
        self.product_name = ProxyObj()  # 产品名称
        self.product_code = ProxyObj()  # 产品编码
        self.product_length = ProxyObj()  # 产品长度
        self.product_diameter = ProxyObj()  # 产品直径
        self.template_path = ProxyObj()  # 产品模板
        self.hd_area = ProxyObj()  # 色斑面积
        self.match_thres = 0.7 # 置信度阈值
        self.hfbx_enable = ProxyObj()  # 焊缝白线检测
        self.gw_enable = ProxyObj()  # 管尾检测

        if verify:
            self._detect_service.start_listener()

    def load_product_info(self):
        if self.product_id is not None:
            product: Product = DBService.get_product_by_id(self.product_id)
            if product:
                self._current_product = product
                self.product_name.data = self._current_product.name
                self.product_code.data = self._current_product.code
                self.product_length.data = self._current_product.length

                _product_config = self._current_product.parameter.productConfig
                self.hfbx_enable.data = _product_config.hfbx_enable
                self.anomalib_enable.data = _product_config.anomalib_enable
                self.sb_area.data = _product_config.sb_area
                self.zy_sb_area.data = _product_config.zy_sb_area
                self.hh_len.data = _product_config.hh_length
                self.secha_enable.data = _product_config.secha_enable
                self.secha_min.data = _product_config.secha_min
                self.secha_max.data = _product_config.secha_max
                self.cq_time.data = _product_config.cq_time
                self.cq_delay.data = _product_config.cq_delay
                self.match_thres = _product_config.match_thres

                self.template_path.data = str(Path(self._current_product.template))
        else:
            self.hd_area.data = 1.0
            self.hfbx_enable.data = False
            self.gw_enable.data = False
            self.match_thres = 0.7

        # 解除绑定，避免影响小数位输入
        self.product_length.valueChanged.disconnect()
        self.sb_area.valueChanged.disconnect()
        self.zy_sb_area.valueChanged.disconnect()
        self.hh_len.valueChanged.disconnect()

    def save_product(self, image):
        if self.product_id is not None:
            self._current_product.name = self.product_name.data
            self._current_product.code = self.product_code.data
            self._current_product.length = self.product_length.data
            self._current_product.diameter = self.product_diameter.data
            self._current_product.hfbx_enable = self.hfbx_enable.data
            self._current_product.gw_enable = self.gw_enable.data
            self._current_product.hd_area = self.hd_area.data
            self._current_product.color_diff_area = json.dumps(self.color_diff_area)
            self._current_product.secha_min = self.secha_min.data
            self._current_product.secha_max = self.secha_max.data
            self._current_product.offset_areas = json.dumps(self.offset_areas)
            self._current_product.offset_x = self.offset_x
            self._current_product.offset_y = self.offset_y
            self._current_product.not_detects = json.dumps(self.not_detects)
            self._current_product.cq_time = self.cq_time.data
            self._current_product.cq_delay = self.cq_delay.data
            self._current_product.sk_thres = self.sk_thres
            self._current_product.qy_thres = self.qy_thres
            self._current_product.cy_thres = self.cy_thres
            self._current_product.match_thres = self.match_thres
            self._current_product.anomalib_enable = self.anomalib_enable.data

            self._current_product.save()
            return self.product_id
        else:
            t = QDateTime.currentDateTime().toString("yyMMddhhmmss")
            p = Path(SYS_SAVE_TEMPLATE_FOLDER)
            p.mkdir(exist_ok=True)
            imgSrc = f"{p}/{t}.jpg"
            cv2.imwrite(str(Path(imgSrc)), image)

            new_entry = Product.create(
                state=0,
                name=self.product_name.data,
                code=self.product_code.data,
                template=imgSrc,
                length=self.product_length.data,
                white_enable=self.white_enable.data,
                sb_area=self.sb_area.data,
                zy_sb_area=self.zy_sb_area.data,
                hh_length=self.hh_len.data,
                color_diff_area=json.dumps(self.color_diff_area),
                secha_enable=self.secha_enable.data,
                secha_min=self.secha_min.data,
                secha_max=self.secha_max.data,
                offset_areas=json.dumps(self.offset_areas),
                offset_x=self.offset_x,
                offset_y=self.offset_y,
                not_detects=json.dumps(self.not_detects),
                camera_config=self.cameraConfig.to_json(),
                cq_time=self.cq_time.data,
                cq_delay=self.cq_delay.data,
                sk_thres=self.sk_thres,
                qy_thres=self.qy_thres,
                cy_thres=self.cy_thres,
                match_thres=self.match_thres,
                anomalib_enable=self.anomalib_enable.data,
            )
            self.product_id = new_entry.id
            return new_entry.id

    def _notfiy_not_detect_nms(self, not_detects):
        self.not_detects = not_detects
        self.not_detect_nums.data = len(self.not_detects)

    def _notfiy_offset_nms(self, offset_areas, offset_x, offset_y):
        self.offset_areas = offset_areas
        self.offset_x = offset_x
        self.offset_y = offset_y
        self.offset_nums.data = len(self.offset_areas)

    def _notfiy_threshold(self, sk_thres, qy_thres, cy_thres, match_thres):
        self.sk_thres = sk_thres
        self.qy_thres = qy_thres
        self.cy_thres = cy_thres
        self.match_thres = match_thres

    def verify_result(self, solt):
        self._detect_service.verify_update.connect(solt)

    def do_verify(self, target, h, w):
        # 创建非检测区域掩膜
        productConfig = ProductConfig(
            white_enable=self.white_enable.data,
            sb_area=Decimal(str(self.sb_area.data)),
            zy_sb_area=Decimal(str(self.zy_sb_area.data)),
            hh_length=Decimal(str(self.hh_len.data)),
            color_diff_area=self.color_diff_area,
            secha_enable=self.secha_enable.data,
            secha_min=self.secha_min.data,
            secha_max=self.secha_max.data,
            offset_areas=self.offset_areas,
            offset_x=Decimal(str(self.offset_x)),
            offset_y=Decimal(str(self.offset_y)),
            sk_thres=self.sk_thres,
            qy_thres=self.qy_thres,
            cy_thres=self.cy_thres,
            match_thres=self.match_thres,
            anomalib_enable=self.anomalib_enable.data,
        )
        not_detect_area = self.not_detects
        mask = np.ones((h, w), dtype=np.uint8) * 255
        for area in not_detect_area:
            x, y, w, h = area[:4]
            mask[int(y) : int(y) + int(h), int(x) : int(x + w)] = 0  # 设置为黑色
        productConfig.not_detect_mask = mask
        self._detect_service.recive_message({"type": DETECTMSG.VERIFY_DETECT, "image_buff": target, "detect_param": productConfig})

    def do_verify_cq(self):
        self._plc_service.send_child_message({"type": PLC_RECIVE_MSG_TYPE.CQ_VERIFY, "cq_time": self.cq_time.data, "cq_delay": self.cq_delay.data})

    def destory(self):
        if self.verify:
            self._detect_service.stop_listener()
