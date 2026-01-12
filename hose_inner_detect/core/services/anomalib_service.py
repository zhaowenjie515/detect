from multiprocessing import Pipe, Process
from pathlib import Path
import threading

from PySide6.QtCore import QObject, Signal, QTimer
from loguru import logger

from config.config import SYS_ANOMALIB_MODEL_FOLDER, SYS_SAVE_FOLDER
from constants.constant import LISTENER_STOP
from utils.util import load_config


config = load_config("config\settings.yml")
min_sample_size = config.get("min_sample_size")
check_interval_secs = config.get("check_interval_secs")
config = None


class AnomalibService(QObject):
    anomalib_update = Signal(int)

    def __init__(self):
        super().__init__()
        self.listener_thread = None
        self._listener_running = False
        self.product_id = None
        self.product_code = None

        self.det_parent_conn, self.det_child_conn = Pipe(True)
        self.worker: Process = None

        self._check_timer = QTimer()
        self._check_timer.timeout.connect(self._check_ok_samples)
        # self.start_listener()

    def _listener_anomalib(self):
        while True:
            try:
                data = self.det_parent_conn.recv()
                if data == LISTENER_STOP:
                    break
                self.anomalib_update.emit(data)
                break
            except Exception as err:
                logger.exception("A模型处理异常")
        self.listener_thread = None

    def set_id_code(self, id, code):
        if id == self.product_id:
            return  # 相同的ID，无需操作

        self.product_id = id
        self.product_code = code

        self._stop_listener()
        self._stop_worker()

        model_path = self._get_model_path()
        if not model_path.exists():
            # 模型不存在，启动监听器收集数据
            self._start_listener()

    def _start_listener(self) -> None:
        """启动数据收集监听器（使用QT定时器）"""
        if self.product_id is None:
            return

        self._listener_running = True

        self._check_timer.start(check_interval_secs * 1000)  # 转换为毫秒
        # 立即检查一次，而不是等待第一个间隔
        self._check_ok_samples()

    def _stop_listener(self) -> None:
        """停止数据收集监听器"""
        self._listener_running = False
        if self._check_timer.isActive():
            self._check_timer.stop()

    def _get_ok_folder_path(self) -> Path:
        """获取当前产品OK样本的存储路径"""
        return Path(rf"{SYS_SAVE_FOLDER}\{self.product_code}\OK")

    def _get_model_path(self) -> Path:
        """获取当前产品模型的路径"""
        return Path(rf"{SYS_ANOMALIB_MODEL_FOLDER}\{self.product_id}\weights\torch\model.pt")

    def _count_ok_samples(self) -> tuple:
        """高效地统计OK样本的数量"""
        ok_folder = self._get_ok_folder_path()
        if not ok_folder.exists() or not ok_folder.is_dir():
            return None, 0

        # 子文件夹按时间排序
        sub_folders = sorted([f for f in ok_folder.iterdir() if f.is_dir()], key=lambda x: x.stat().st_mtime, reverse=True)
        if len(sub_folders) == 0:
            return None, 0
        # 最新文件夹
        latest_folder = sub_folders[0]

        # 遍历子文件夹
        count = 0
        if latest_folder.is_dir():
            # 使用迭代器，避免创建巨大列表，只计数
            for _ in latest_folder.glob("*.jpg"):
                count += 1
                if count >= min_sample_size:
                    break
            return latest_folder.absolute(), count

        return None, 0

    def _check_ok_samples(self) -> None:
        """由定时器触发，检查OK样本数量"""
        if not self._listener_running:
            return

        try:
            floder, current_count = self._count_ok_samples()

            if current_count >= min_sample_size:
                from core.workers.anomalib_worker import AnomalibWorker

                self.worker = AnomalibWorker(self.product_id, floder, send_pipe=self.det_child_conn)
                self.worker.start()
                self._stop_listener()  # 停止检查和定时器
                self._start_listener_anomalib()  # 启动Anomalib监听器

        except Exception as e:
            logger.exception(f"Error checking OK samples: {e}")
            self._stop_listener()

    def _start_listener_anomalib(self):
        if self.listener_thread is None:
            self.listener_thread = threading.Thread(target=self._listener_anomalib, daemon=True)
            self.listener_thread.start()

    def _stop_listener_anomalib(self):
        if self.listener_thread is not None:
            self.det_child_conn.send(LISTENER_STOP)

    def _stop_worker(self) -> None:
        """停止Anomalib工作线程"""
        if self.worker is not None and self.worker.is_alive():
            self.worker.terminate()
            self.worker = None

    def destory(self):
        self._stop_listener_anomalib()
        self._stop_listener()
        self._stop_worker()
        self.worker = None
        self.det_parent_conn.close()
        self.det_child_conn.close()


class AnomalibServiceSingleton:
    """Anomalib检测服务单例类"""

    _instance_lock = threading.Lock()
    _instance = None
    _initialized = False

    _anomalib_service: AnomalibService = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            with cls._instance_lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._anomalib_service = AnomalibService()
                    cls._initialized = True
        return cls._instance

    @property
    def service(self):
        """获取Service1实例"""
        if not self._initialized:
            raise RuntimeError("AnomalibServiceSingleton not initialized")
        return self._anomalib_service

    @classmethod
    def destory(cls):
        """重置单例（主要用于测试）"""
        with cls._instance_lock:
            if cls._anomalib_service is not None:
                cls._anomalib_service.destory()
            cls._anomalib_service = None
            cls._instance = None
            cls._initialized = False
