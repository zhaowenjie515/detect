from PySide6.QtCore import Signal
from PySide6.QtGui import QImage
from loguru import logger

from constants.constant import EVENT_RELOAD_PRODUCT
from core.proxy.proxy_obj import ProxyObj
from core.services.config_service import ConfigServiceSingleton
from core.services.db_service import DBService
from core.services.plc_service import PLCServiceSingleton
from db.models import Config
from utils.event_bus import EventBus
from views.vvms.base_vm import BaseViewModel


class SettingsViewModel(BaseViewModel):
    image_updated = Signal(QImage)  # 定位图像

    def __init__(self):
        super().__init__()
        self._conif_service = ConfigServiceSingleton().service
        self._config_info: Config = None

        self.tcp_ip = ProxyObj()  # TCP IP
        self.tcp_port = ProxyObj()  # TCP 端口
        self.camera_host1 = ProxyObj()  # 相机1 IP
        self.localhost1 = ProxyObj()  # 相机1 网口IP
        self.camera_host2 = ProxyObj()  # 相机2 IP
        self.localhost2 = ProxyObj()  # 相机2 网口IP
        self.save_ok = ProxyObj()  # 保存图片
        self.full_show = ProxyObj()  # 全屏显示
        self.sort_num = ProxyObj()  # 分拣工位
        self.sort_delay = ProxyObj()  # 分拣延迟
        self.grab_delay = ProxyObj()  # 采集延迟
        self.warn_max = ProxyObj()  # 连续告警数

    def load_config_info(self):
        info = DBService.get_config()
        if info:
            self._config_info = info
            self.tcp_ip.data = self._config_info.host
            self.tcp_port.data = self._config_info.port
            self.tcp_ip.data = self._config_info.host
            self.tcp_port.data = self._config_info.port
            self.camera_host1.data = self._config_info.camera_host1
            self.localhost1.data = self._config_info.localhost1
            self.camera_host2.data = self._config_info.camera_host2
            self.localhost2.data = self._config_info.localhost2
            self.save_ok.data = self._config_info.save_ok
            self.full_show.data = self._config_info.is_full_show
            self.save_ok.data = self._config_info.save_ok
            self.full_show.data = self._config_info.is_full_show
            self.sort_num.data = self._config_info.sort_num
            self.sort_delay.data = self._config_info.sort_delay
            self.grab_delay.data = self._config_info.grab_delay
            self.warn_max.data = self._config_info.warn_max

    def save(self):
        self._config_info.host = self.tcp_ip.data
        self._config_info.port = self.tcp_port.data
        self._config_info.camera_host1 = self.camera_host1.data
        self._config_info.localhost1 = self.localhost1.data
        self._config_info.camera_host2 = self.camera_host2.data
        self._config_info.localhost2 = self.localhost2.data
        self._config_info.save_ok = bool(self.save_ok.data)
        self._config_info.is_full_show = bool(self.full_show.data)
        self._config_info.sort_num = self.sort_num.data
        self._config_info.sort_delay = self.sort_delay.data
        self._config_info.grab_delay = self.grab_delay.data
        self._config_info.warn_max = self.warn_max.data
        self._config_info.save()

        try:
            self._conif_service.load_db_config()
            PLCServiceSingleton().service.re_init()
            EventBus().publish(EVENT_RELOAD_PRODUCT)
        except Exception as e:
            logger.error(f"重新初始化PLC进程失败: {e}")
