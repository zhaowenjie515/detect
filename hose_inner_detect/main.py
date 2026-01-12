from __future__ import annotations
import typing_extensions

import os
os.environ['KMP_DUPLICATE_LIB_OK'] = 'True'  # 这行必须在 import torch 等库之前

import atexit
import sys
import warnings
from multiprocessing import freeze_support

from PySide6 import QtCore
from PySide6.QtCore import QTimer, QTranslator, Qt, Slot
from loguru import logger
import torch

torch.set_float32_matmul_precision("high")

from PySide6.QtGui import QFont, QGuiApplication, QPixmap
from PySide6.QtWidgets import QApplication, QMessageBox, QSplashScreen
from config.config import SYS_COMPANY, SYS_PRODUCT, SYS_VERSION
from core.services.anomalib_service import AnomalibServiceSingleton
from core.services.camera_service import CameraServiceSingleton
from core.services.config_service import ConfigService, ConfigServiceSingleton
from core.services.detect_service import DetectServiceSingleton
from core.services.plc_service import PLCServiceSingleton
from core.services.save_service import SaveServiceSingleton
from utils.api import upload_status_async
from utils.loguru_setting import setup_logging
from utils.util import activate_window, check_exe_isrunning
from views.vvms.auth_v import AuthWindow
from views.vvms.main_v import MainWindow
from utils.style_loader import StyleLoader

warnings.filterwarnings("ignore", category=RuntimeWarning, message="Failed to disconnect")


def except_hook(exctype, value, traceback):
    logger.opt(exception=(exctype, value, traceback)).error("系统异常")


sys.excepthook = except_hook  # 全局捕获异常（对Access Violation可能无效）


# 在 Windows 的 spawn模式下，子进程必须重新导入主模块，导致模块顶层的代码（包括装饰器）在子进程中再次执行
# @atexit.register
def cleanUp():
    global uuid
    upload_status_async(uuid, 1)

    PLCServiceSingleton.destory()
    CameraServiceSingleton.destory()
    SaveServiceSingleton.destory()
    DetectServiceSingleton.destory()
    AnomalibServiceSingleton.destory()

    logger.info(">>>>退出检测系统。<<<<")


def check_auth():
    """授权验证"""
    global uuid
    authWindow = AuthWindow()
    authWindow.exec()

    uuid = authWindow.uuid

    if not authWindow.is_active:
        sys.exit(0)

    upload_status_async(uuid, 0)


def splash():
    """显示启动画面"""
    startShow = QSplashScreen(QPixmap(":/icons/resources/pic/startshow.png"))
    startShow.show()

    screen = QGuiApplication.primaryScreen().availableGeometry()
    size = startShow.geometry()
    startShow.move(round((screen.width() - size.width()) / 2), round((screen.height() - size.height()) / 2))

    startShow.setFont(QFont("宋体", 16))

    # camera_service.progress_updated.connect(lambda msg: startShow.showMessage(msg, Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignHCenter, Qt.GlobalColor.white))
    return startShow


def init_services():
    """初始化服务"""
    global camera_service
    global config_service
    global plc_service
    global save_service
    global detect_service

    plc_service = PLCServiceSingleton().service
    config_service = ConfigServiceSingleton().service
    save_service = SaveServiceSingleton().service
    detect_service = DetectServiceSingleton().service
    detect_service.plc_update.connect(plc_service.recive_message)  # 检测回调触发PLC
    plc_service.signal_received.connect(_grab_delay)  # PLC信号触发相机拍照
    # camera_service.grab_detect.connect(detect_service.recive_message)  # 取图回调触发检测
    # camera_service.device_error.connect(plc_service.recive_message)  # 异常回调触发告警


@Slot(int)
def _grab_delay(index):
    global camera_service
    global config_service
    QTimer.singleShot(config_service.grab_delay, lambda: camera_service.trigger(index))


if __name__ == "__main__":
    freeze_support()
    setup_logging()
    logger.info(f"***{SYS_COMPANY}{SYS_PRODUCT}（{SYS_VERSION}） 202505291600***")

    global camera_service
    global config_service
    global plc_service
    global save_service
    global detect_service
    global uuid

    uuid = ""

    camera_service = None
    config_service: ConfigService = None
    plc_service = None
    save_service = None
    detect_service = None

    # 检查是否已经有一个实例在运行
    is_running = check_exe_isrunning()
    if is_running:
        activate_window(f"{SYS_COMPANY}{SYS_PRODUCT}")
        sys.exit(0)

    app = QApplication(sys.argv)

    # 设置中文显示
    translator = QTranslator()
    if translator.load(QtCore.QLocale(), "qt_zh_CN.qm", "", QtCore.QLibraryInfo.path(QtCore.QLibraryInfo.LibraryPath.TranslationsPath)):
        app.installTranslator(translator)

    # 校验授权
    # check_auth()

    # 初始化相机服务
    # camera_service = CameraServiceSingleton().service

    # 设置启动画面
    startShow = splash()
    app.processEvents()

    # 加载相机设备
    # ok, msg = camera_service.load_device()
    # if not ok:
    #     QMessageBox().warning(startShow, "错误", msg, QMessageBox.StandardButton.Ok)
    #     sys.exit(0)

    # 初始化服务项
    init_services()

    style_loader = StyleLoader(app)
    style_loader.load_theme("light")

    # 创建主界面
    main_window = MainWindow(style_loader)

    def start():
        startShow.close()
        main_window.show()

    QTimer.singleShot(200, start)  # 0.2秒后关闭启动画面

    atexit.register(cleanUp)
    sys.exit(app.exec())
