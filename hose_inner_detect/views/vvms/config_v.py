from pathlib import Path

from PySide6.QtCore import Qt, Slot
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import QFileDialog, QMessageBox
import cv2
from loguru import logger


from config.config import SYS_SAVE_FOLDER
from constants.constant import EVENT_SWITCH_PRODUCT
from core.services.db_service import DBService
from core.services.detect_result import DetectResult
from db.product_config import CameraConfig
from utils.event_bus import EventBus
from views.vvms.config_vm import ConfigViewModel
from views.ui.config import Ui_ConfigWindow
from views.widgets.component import SampleDialogWindow


class ConfigWindow(
    SampleDialogWindow,
    Ui_ConfigWindow,
):
    def __init__(self, verify=False, product_id=None, camera_config: CameraConfig = None, template=None, parent=None):
        """主界面"""
        super().__init__(f"产品参数配置", parent)
        self.vm: ConfigViewModel = ConfigViewModel(verify, product_id, camera_config)

        self.verify = verify
        self.product_id = product_id
        self.template = template
        self.verify_file = None

        self._init_ui()

        if self.template is not None:
            self._show_template()

        self._dialog()
        self._setup_bindings()

        self.vm.load_product_info()

        all_labels = list(map(lambda x: [p * self.lab_template.width() / self.template.shape[1] for p in x[:4]] + [x[4]], self.vm.not_detects + self.vm.offset_areas))
        self.lab_template.add_multiple_label(labels=all_labels)

    def _init_ui(self):
        if self.verify:
            self.btn_save.hide()
            self.edt_name.setDisabled(True)
            self.edt_code.setDisabled(True)
            self.dpb_length.setDisabled(True)
            # 保存参数按钮
            self.btn_save_verify.clicked.connect(lambda: logger.info(">>>>点击保存按钮"))
            self.btn_save_verify.clicked.connect(self._save_product)
            self.vm.verify_result(self.reulst_update)

            # 验证吹气
            self.btn_do_verify_cq.clicked.connect(self.vm.do_verify_cq)
        else:
            self.gb_verify.hide()
            self.btn_do_verify_cq.hide()
            self.btn_save.show()
            # 保存按钮
            self.btn_save.clicked.connect(lambda: logger.info(">>>>点击保存按钮"))
            self.btn_save.clicked.connect(self._save_product)

        self.lab_template.setEditabled(False)
        # 非检测区域设置
        self.btn_not_detect.clicked.connect(self._open_not_detect_window)
        # 版位偏移
        self.btn_offset.clicked.connect(self._open_offset_areas_window)
        # 色差检测
        self.btn_color.clicked.connect(self._open_color_window)
        # 置信度检测
        self.btn_thres.clicked.connect(self._open_thres_window)

        self.btn_white.SetDrawType(1)
        self.btn_anomalib.SetDrawType(1)
        self.edt_name.setFocus()

    def _setup_bindings(self):
        # 绑定ViewModel信号到UI更新
        self.vm.product_name.valueChanged.connect(self.edt_name.setText)
        self.edt_name.textChanged.connect(self.vm.product_name.setValue)

        self.vm.product_code.valueChanged.connect(self.edt_code.setText)
        self.edt_code.textChanged.connect(self.vm.product_code.setValue)

        self.vm.product_length.valueChanged.connect(self.dpb_length.setValue)
        self.dpb_length.valueChanged.connect(self.vm.product_length.setValue)

        self.vm.pro.valueChanged.connect(self.dpb_sb_area.setValue)
        self.dpb_sb_area.valueChanged.connect(self.vm.sb_area.setValue)

        self.vm.zy_sb_area.valueChanged.connect(self.dpb_zy_sb_area.setValue)
        self.dpb_zy_sb_area.valueChanged.connect(self.vm.zy_sb_area.setValue)

        self.vm.hh_len.valueChanged.connect(self.dpb_hh_len.setValue)
        self.dpb_hh_len.valueChanged.connect(self.vm.hh_len.setValue)

        self.vm.secha_max.valueChanged.connect(lambda v: self.lab_secha_max.setText(str(v)))
        self.vm.secha_min.valueChanged.connect(lambda v: self.lab_secha_min.setText(str(v)))

        self.vm.not_detect_nums.valueChanged.connect(lambda v: self.lab_not_detect_nums.setText(str(v)))

        self.vm.offset_nums.valueChanged.connect(lambda v: self.lab_offset_nums.setText(str(v)))

        self.vm.white_enable.valueChanged.connect(self.btn_white.setChecked)
        self.btn_white.stateChanged.connect(self.vm.white_enable.setValue)

        self.vm.cq_time.valueChanged.connect(self.spb_cq_time.setValue)
        self.spb_cq_time.valueChanged.connect(self.vm.cq_time.setValue)

        self.vm.cq_delay.valueChanged.connect(self.spb_cq_delay.setValue)
        self.spb_cq_delay.valueChanged.connect(self.vm.cq_delay.setValue)

        self.vm.anomalib_enable.valueChanged.connect(self.btn_anomalib.setChecked)
        self.btn_anomalib.stateChanged.connect(self.vm.anomalib_enable.setValue)

        self.vm.template_path.valueChanged.connect(self.show_template)

    def _chose_target(self):
        root = str(Path(f"{SYS_SAVE_FOLDER}\{self.vm.product_code.data}")) if self.verify_file is None else str(self.verify_file)
        license_file_path, _ = QFileDialog.getOpenFileName(self, "选择检测图样", root, "图样 (*.jpg *.png);;")

        if not license_file_path:
            return

        self.verify_file = Path(license_file_path.strip())

        self._do_verify()

    def _do_verify(self):
        if self.verify_file is None:
            QMessageBox().warning(self, "警告", "请先选择验证图片")
            return
        target = cv2.imread(str(self.verify_file))
        self.vm.do_verify(target, self.template.shape[0], self.template.shape[1])
        self.btn_do_verify.setDisabled(True)
        self.btn_do_verify.setText("验证中...")

    @Slot(str)
    def show_template(self, img_path):
        self.template = cv2.imread(img_path)
        self._show_template()

    def _show_template(self):
        _template = cv2.cvtColor(self.template, cv2.COLOR_BGR2RGB)
        QImg = QImage(_template, _template.shape[1], _template.shape[0], _template.shape[1] * 3, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(QImg)
        # 裁剪后图片高度
        # target_height = int((self.lab_template.width() / pixmap.width()) * pixmap.height())
        # 图片比例调整，居中显示
        # self.lab_template.resize(self.lab_template.width(), target_height)

        scaled_pixmap = pixmap.scaled(self.lab_template.width(), self.lab_template.height(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)  # 保持比例  # 平滑缩放
        self.lab_template.setFixedSize(scaled_pixmap.width(), scaled_pixmap.height())
        self.lab_template.setPixmap(scaled_pixmap)

        if self.product_id is not None:
            self.vm.not_detects = list(map(lambda x: [round(p * self.lab_template.width() / self.lab_template.pixmap().width(), 2) for p in x], self.vm.not_detects))

        # self._label_init()

    @Slot(DetectResult)
    def reulst_update(self, data: DetectResult):
        """更新检测结果预览图像"""
        img = data.img
        if img is not None:
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            QImg = QImage(img, img.shape[1], img.shape[0], img.shape[1] * 3, QImage.Format_RGB888)
            pixmap = QPixmap.fromImage(QImg)

            scaled_pixmap = pixmap.scaled(self.lab_template.width(), self.lab_template.height(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)  # 保持比例  # 平滑缩放
            self.lab_template.setFixedSize(scaled_pixmap.width(), scaled_pixmap.height())
            self.lab_template.setPixmap(scaled_pixmap)

            all_labels = list(map(lambda x: [p * self.lab_template.width() / self.template.shape[1] for p in x[:4]] + [x[4]], self.vm.not_detects + self.vm.offset_areas))
            self.lab_template.add_multiple_label(labels=all_labels)
        self.btn_do_verify.setDisabled(False)
        self.btn_do_verify.setText("验   证")

    def notfiy_not_detect_nms(self, not_detects):
        _not_detects = list(map(lambda x: [p * self.lab_template.width() / self.template.shape[1] for p in x[:4]] + [x[4]], not_detects + self.vm.offset_areas))
        self.lab_template.add_multiple_label(labels=_not_detects)
        self.vm._notfiy_not_detect_nms(not_detects)

    def notfiy_offset_nms(self, offset_areas, offset_x, offset_y):
        _offset_areas = list(map(lambda x: [p * self.lab_template.width() / self.template.shape[1] for p in x[:4]] + [x[4]], offset_areas + self.vm.not_detects))
        self.lab_template.add_multiple_label(labels=_offset_areas)
        # 未设置版位偏移区域时，显示0，0
        if len(offset_areas) == 0:
            offset_x = 0
            offset_y = 0
        self.vm._notfiy_offset_nms(offset_areas, offset_x, offset_y)

    def notfiy_threshold(self, sk_thres, qy_thres, cy_thres, match_thres):
        self.vm._notfiy_threshold(sk_thres, qy_thres, cy_thres, match_thres)

    def notify_color_diff(self, is_color_detect: bool = False, color_max: int = 0, color_min: int = 0, color_diff_area: dict = {}):
        if is_color_detect:
            self.lab_secha_max.setText(str(color_max))
            self.lab_secha_min.setText(str(color_min))
        else:
            self.lab_secha_max.setText("--")
            self.lab_secha_min.setText("--")
        self.vm.secha_enable.data = is_color_detect
        self.vm.secha_max.data = color_max
        self.vm.secha_min.data = color_min
        self.vm.color_diff_area = color_diff_area

    def _save_product(self):
        if len(self.edt_name.text()) == 0:
            QMessageBox().warning(self, "错误", "未输入产品名称")
            self.edt_name.setFocus()
            return
        if len(self.edt_code.text()) == 0:
            reply = QMessageBox().warning(self, "错误", "未输入产品编号")
            self.edt_code.setFocus()
            return
        if self.dpb_length.value() == 0:
            reply = QMessageBox().warning(self, "错误", "未输入产品直径")
            self.dpb_length.setFocus()
            return

        if self.product_id is None:
            res = DBService.is_product_code_exist(self.edt_code.text())
            folder = Path(f"{SYS_SAVE_FOLDER}\{self.edt_code.text()}")
            if res and folder.exists():
                reply = QMessageBox().warning(self, "错误", "该产品编号已存在，请重新输入")
                self.edt_code.setFocus()
                return
            title = "确认保存?"
        else:
            title = "确认更新?"

        reply = QMessageBox().question(self, "确认", title, QMessageBox.StandardButton.Ok, QMessageBox.StandardButton.Cancel)
        if reply == QMessageBox.StandardButton.Ok:

            res_id = self.vm.save_product(self.template)
            if self.product_id is None:  # 新增产品时需要关闭模板界面
                self.parent().close()
            EventBus().publish(EVENT_SWITCH_PRODUCT, res_id)
            self.close()

    def closeEvent(self, event):
        # if event.spontaneous():  # 返回True表示是系统产生的关闭事件(如点击X按钮)
        #     self.vm.destory()
        super().closeEvent(event)
        self.vm.destory()
        self.template = None
        self.vm = None
