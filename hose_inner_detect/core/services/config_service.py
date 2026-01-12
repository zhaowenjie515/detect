import threading

from PySide6.QtCore import QObject

from core.proxy.proxy_obj import ProxyObj
from core.services.db_service import DBService
from utils.util import calculate_axial_resolution, calculate_lateral_resolution, load_config

#
# config = load_config("config\settings.yml")
# focal_length = config.get("focal_length")  # 焦距
# pixels = config.get("pixels")  # 像元大小
# rev = config.get("rev")  # 转速r/s
# None


class ConfigService(QObject):

    def __init__(self):
        super().__init__()
        self.full_window = ProxyObj()
        self.save_ok = ProxyObj()
        self.distance: int = 0
        self.grab_delay: int = 0
        self.camera_ip1 = None
        self.localhost1 = None
        self.camera_ip2 = None
        self.localhost2 = None

        self.load_db_config()

    def load_db_config(self):
        query = DBService().get_config()
        self.full_window.data = bool(query.is_full_show)
        self.save_ok.data = bool(query.save_ok)
        self.grab_delay = query.grab_delay


class ConfigServiceSingleton:
    """PLC服务单例类"""

    _instance_lock = threading.Lock()
    _instance = None
    _initialized = False

    _config_service: ConfigService = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            with cls._instance_lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._config_service = ConfigService(*args, **kwargs)
                    cls._initialized = True
        return cls._instance

    @property
    def service(self):
        """获取Service实例"""
        if not self._initialized:
            raise RuntimeError("ConfigServiceSingleton not initialized")
        return self._config_service

    @classmethod
    def destory(cls):
        """重置单例（主要用于测试）"""
        with cls._instance_lock:
            cls._config_service = None
            cls._instance = None
            cls._initialized = False
