from multiprocessing import Queue
import threading

from loguru import logger
from PySide6.QtCore import QObject, Signal, Slot

from core.services.detect_result import DetectResult
from core.workers.save_worker import SaveWorker


class SaveService(QObject):
    message_received = Signal(str)

    def __init__(self):
        super().__init__()
        self.recive_queue = Queue()
        self.recive_queue.cancel_join_thread()

        self.worker = SaveWorker(queue=self.recive_queue)
        self.worker.start()

    def destory(self):
        self.worker.terminate()
        self.recive_queue.close()
        self.worker = None
        self.recive_queue = None

    @Slot(DetectResult)
    def recive_message(self, message):
        try:
            self.recive_queue.put(message)
        except Exception as e:
            logger.exception("图片保存服务接受消息异常")


class SaveServiceSingleton:
    """图片保存服务单例类"""

    _instance_lock = threading.Lock()
    _instance = None
    _initialized = False

    _save_service: SaveService = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            with cls._instance_lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._save_service = SaveService(*args, **kwargs)
                    cls._initialized = True
        return cls._instance

    @property
    def service(self):
        """获取Service实例"""
        if not self._initialized:
            raise RuntimeError("SaveServiceSingleton not initialized")
        return self._save_service

    @classmethod
    def destory(cls):
        """重置单例（主要用于测试）"""
        with cls._instance_lock:
            if cls._save_service is not None:
                cls._save_service.destory()
            cls._save_service = None
            cls._instance = None
            cls._initialized = False
