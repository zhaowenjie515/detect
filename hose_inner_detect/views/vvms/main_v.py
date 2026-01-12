from datetime import datetime
from functools import partial
import heapq
import os
from pathlib import Path
import threading
import sys
import cv2  # 新增：导入OpenCV用于图片处理

from PySide6.QtCore import QTimer, Qt, Slot
from PySide6.QtGui import QFontMetrics, QImage, QPixmap
from PySide6.QtWidgets import QAbstractItemView, QApplication, QDialog, QHBoxLayout, QMessageBox, QTableWidgetItem, \
    QWidget, QHeaderView
from loguru import logger

# ========== 修复路径处理逻辑 + 切换工作目录 ==========
current_file = os.path.abspath(__file__)
logger.info(f"当前文件路径：{current_file}")
current_dir = os.path.dirname(current_file)
logger.info(f"当前文件所在目录：{current_dir}")
root_dir = os.path.dirname(os.path.dirname(current_dir))
logger.info(f"项目根目录：{root_dir}")
if root_dir not in sys.path:
    sys.path.append(root_dir)
    logger.info(f"根目录已加入sys.path：{root_dir}")
os.chdir(root_dir)
logger.info(f"当前工作目录已切换为项目根目录：{os.getcwd()}")
# ========== 路径处理结束 ==========

# 导入detect全局参数和核心函数
from core.algorithm.detect import (
    AREA_THRESHOLD, INCLUDE_BAIXIAN, CONF_THRESHOLD, IMG_COUNT,
    detect_val_random_image, filter_small_area_defects, DEFECT_CLASS_NAMES
)
from config.config import SYS_SAVE_FOLDER
from constants.constant import EVENT_RELOAD_PRODUCT, EVENT_SWITCH_PRODUCT
from controllers.theme_manager import QPushButton, ThemeController
from core.services.detect_service import DetectResult
from core.services.detect_result import RESULTTYPE
from db.models import Product
from utils.event_bus import EventBus
from utils.util import qt_debounce
from views.vvms.clean_v import CleanProgressDialog
from views.vvms.config_v import ConfigWindow
from views.vvms.settings_v import SettingsWindow
from views.vvms.main_vm import EnableUpdateSignal, MainViewModel
from views.ui.main_inner import Ui_MainWindow
from views.vvms.password_v import PWDWindow
from views.widgets.component import SampleMainWindow, ThumbnailDelegate
from views.widgets.loading_dialog import LoadingDialog

# 导入YOLO预测器
from net.predict import YOLODefectPredictor


class MainWindow(
    SampleMainWindow,
    Ui_MainWindow,
):
    def __init__(self, style_loader):
        """主界面"""
        super().__init__()
        self.vm: MainViewModel = MainViewModel()
        self.theme_controller = ThemeController(style_loader)

        self.loading = None
        self.detect_service_enable = False
        self.plc_enable = False
        self.keyword_cache = ""
        self.topN = []

        # 初始化YOLO预测器（关联predict.py路径）
        self.yolo_predictor = YOLODefectPredictor(
            val_img_dir=r"D:\deeplearning\can_surface_defect-master_2\net\dd10\images\val",
            model_path=r"D:\deeplearning\can_surface_defect-master_2\net\best0.76.pt",
            conf_thresh=CONF_THRESHOLD,
            img_count=IMG_COUNT
        )

        self._init_ui()
        self._dialog()
        self._setup_bindings()
        self._register_event()
        self.vm.load_time()
        self.vm.load_product_list()

        self.timer_pie = QTimer()
        self.timer_pie.timeout.connect(self._update_piechart)

        # ===================== 绑定新增控件信号 =====================
        # 先判断控件是否存在（避免启动报错）
        if hasattr(self, "spin_hd_area"):
            self.spin_hd_area.setValue(AREA_THRESHOLD)
            self.spin_hd_area.valueChanged.connect(self.on_hd_area_changed)
        if hasattr(self, "check_baixian"):
            self.check_baixian.setChecked(INCLUDE_BAIXIAN)
            self.check_baixian.stateChanged.connect(self.on_baixian_toggled)
        if hasattr(self, "dspin_conf"):
            self.dspin_conf.setValue(CONF_THRESHOLD)
            self.dspin_conf.valueChanged.connect(self.on_conf_changed)
        if hasattr(self, "bt_apply_param"):
            self.bt_apply_param.clicked.connect(self.on_apply_param_clicked)

    def _init_ui(self):
        # 注释相机相关逻辑
        logger.warning("相机设备异常监听已注释")
        self.bt_begin.clicked.connect(lambda: logger.info(">>>>点击开始按钮"))
        self.bt_begin.clicked.connect(lambda: CleanProgressDialog(parent=self).exec())
        logger.warning("相机检测启动逻辑已注释")
        self.bt_begin.clicked.connect(lambda: self.timer_pie.start(30000))

    # ========== 控件参数更新槽函数 ==========
    def on_hd_area_changed(self, value):
        """黑点面积阈值更新"""
        global AREA_THRESHOLD
        AREA_THRESHOLD = value
        logger.info(f"✅ 黑点面积阈值更新为：{AREA_THRESHOLD}")

    def on_baixian_toggled(self, state):
        """白线检测开关更新"""
        global INCLUDE_BAIXIAN
        INCLUDE_BAIXIAN = True if state == 2 else False
        logger.info(f"✅ 白线检测状态更新为：{INCLUDE_BAIXIAN}")

    def on_conf_changed(self, value):
        """置信度阈值更新"""
        global CONF_THRESHOLD
        CONF_THRESHOLD = value
        self.yolo_predictor.CONF_THRESH = value  # 同步到预测器
        logger.info(f"✅ 置信度阈值更新为：{CONF_THRESHOLD}")

    # ========== 核心：应用参数并触发检测 ==========
    def on_apply_param_clicked(self):
        try:
            logger.info("\n📌 开始执行缺陷检测（参数已同步）")
            # 1. 调用detect的核心函数
            defect_nums, defect_areas, ng_nums, hd_nums, jd_num, gtkh_num, slbz_num, bm_num, dl_num, jh_num, zz_num, hf_num, gw_num, select_count = detect_val_random_image(
                img_count=IMG_COUNT,
                conf_thresh=CONF_THRESHOLD
            )
            # 2. 过滤小面积缺陷
            filtered_defect_nums = filter_small_area_defects(defect_nums, defect_areas)

            # 3. 加载检测后图片
            detected_img = self._load_latest_detect_image()

            # 4. 显示检测图片到相机2的4个框
            if detected_img is not None:
                self._display_image_to_cam2(detected_img)

            # 5. 整理并显示缺陷结果
            defect_result = self._format_defect_result(
                filtered_defect_nums, ng_nums, hd_nums, jd_num, gtkh_num, slbz_num, bm_num, dl_num, jh_num, zz_num, hf_num, gw_num, select_count
            )
            self._display_defect_result(defect_result)

        except Exception as e:
            logger.error(f"检测执行失败：{e}", exc_info=True)
            self._display_defect_result([f"❌ 检测异常：{str(e)}"])

    # ========== 辅助：加载最新检测图片 ==========
    def _load_latest_detect_image(self):
        """加载temp_predict目录下最新的检测结果图片"""
        temp_dir = "temp_predict"
        if not os.path.exists(temp_dir):
            logger.warning("temp_predict目录不存在，未找到检测图片")
            return None

        # 筛选图片文件并按修改时间排序
        img_files = [
            os.path.join(temp_dir, f) for f in os.listdir(temp_dir)
            if f.lower().endswith((".jpg", ".jpeg", ".png", ".bmp"))
        ]
        if not img_files:
            logger.warning("temp_predict目录下无检测图片")
            return None

        # 取最新修改的图片
        latest_img = max(img_files, key=os.path.getmtime)
        img = cv2.imread(latest_img)
        if img is None:
            logger.warning(f"加载图片失败：{latest_img}")
            return None
        return img

    # ========== 辅助：显示图片到相机2的4个框 ==========
    def _display_image_to_cam2(self, img):
        """将OpenCV图片显示到相机2的QLabel"""
        h, w, ch = img.shape
        bytes_per_line = ch * w
        qt_img = QImage(img.data, w, h, bytes_per_line, QImage.Format_BGR888)
        pixmap = QPixmap.fromImage(qt_img).scaled(
            400, 300, Qt.KeepAspectRatio, Qt.SmoothTransformation
        )

        # 遍历相机2的4个显示框（兼容控件不存在的情况）
        cam2_label_names = ["label_cam2_1", "label_cam2_2", "label_cam2_3", "label_cam2_4"]
        for label_name in cam2_label_names:
            if hasattr(self, label_name):
                label = getattr(self, label_name)
                label.setPixmap(pixmap)
                label.setAlignment(Qt.AlignCenter)

    # ========== 辅助：格式化缺陷结果文本 ==========
    def _format_defect_result(self, filtered_defect_nums, ng_nums, hd_nums, jd_num, gtkh_num, slbz_num, bm_num, dl_num, jh_num, zz_num, hf_num, gw_num, select_count):
        """整理检测结果为可读文本"""
        result = [
            "========== 缺陷检测结果 ==========",
            f"检测图片总数：{select_count} 张",
            f"不良品总数：{ng_nums} 张",
            "",
            "【各类型缺陷数量（过滤后）】"
        ]
        # 遍历缺陷类别，拼接结果
        for cls_idx, count in enumerate(filtered_defect_nums):
            cls_name = DEFECT_CLASS_NAMES[cls_idx]
            result.append(f"{cls_idx}类（{cls_name}）：{count} 个")
        # 拼接细分统计
        result.extend([
            "",
            "【细分缺陷统计】",
            f"黑点总数：{hd_nums} 个",
            f"尖点总数：{jd_num} 个",
            f"管头开花总数：{gtkh_num} 个",
            f"缺料总数：{slbz_num} 个",
            f"半膜总数：{bm_num} 个",
            f"多料总数：{dl_num} 个",
            f"假焊总数：{jh_num} 个",
            f"折皱总数：{zz_num} 个",
            f"白线总数：{hf_num} 个",
            f"三角总数：{gw_num} 个"
        ])
        return result

    # ========== 辅助：显示缺陷结果到文本框 ==========
    def _display_defect_result(self, result_list):
        """显示缺陷结果到文本框（兼容控件不存在的情况）"""
        result_text = "\n".join(result_list)
        if hasattr(self, "textedit_defect"):
            self.textedit_defect.clear()
            self.textedit_defect.append(result_text)
        else:
            # 备用：打印到日志
            logger.info(f"检测结果：\n{result_text}")

    # ========== 空实现：兼容原有未完成的方法 ==========
    def _update_piechart(self):
        pass

    def _setup_bindings(self):
        pass

    def _register_event(self):
        pass

    def _dialog(self):
        pass