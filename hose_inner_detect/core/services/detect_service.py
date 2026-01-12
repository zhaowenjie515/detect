from multiprocessing import Pipe, Queue
import threading
import os
import sys
from PySide6.QtCore import QObject, Signal, Slot
from loguru import logger

# 获取当前文件的绝对路径
current_file = __file__
# 获取项目根目录路径（向上三级）
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(current_file))))
# 将项目根目录添加到Python路径
sys.path.insert(0, project_root)

from constants.constant import LISTENER_STOP
from core.services.detect_result import RESULTTYPE, DetectResult
from core.workers.detect_worker import DetectWorker


class DetectService(QObject):
    plc_update = Signal(dict)
    ui_update = Signal(DetectResult)
    verify_update = Signal(DetectResult)

    def __init__(self):
        super().__init__()
        self.listener_thread = None
        self.recive_queue = Queue()
        self.recive_queue.cancel_join_thread()

        self.det_parent_conn, self.det_child_conn = Pipe(True)
        self.worker = DetectWorker(receive_queue=self.recive_queue, send_pipe=self.det_child_conn)
        self.worker.start()

        self.start_listener()

    def destory(self):
        self.stop_listener()
        self.worker.terminate()
        self.det_parent_conn.close()
        self.det_child_conn.close()
        self.recive_queue.close()
        self.worker = None
        self.recive_queue = None
        self.det_parent_conn = None
        self.det_child_conn = None
        self.plc_update.disconnect()
        self.ui_update.disconnect()

    def _listener(self):
        while True:
            try:
                data: DetectResult = self.det_parent_conn.recv()
                if data == LISTENER_STOP:
                    break
                no_detect = 0  # 正常检测，则重置
                if data.type == RESULTTYPE.RESULT:
                    if data.result != 0:
                        self.plc_update.emit({"msg": b"\x01", "index": data.index})
                    self.ui_update.emit(data)
                elif data.type == RESULTTYPE.INIT:
                    self.ui_update.emit(data)
                else:
                    self.verify_update.emit(data)
            except Exception as err:
                logger.exception("检测结果处理异常")
        self.listener_thread = None

    def stop_listener(self):
        if self.listener_thread is not None:
            self.det_child_conn.send(LISTENER_STOP)

    def start_listener(self):
        if self.listener_thread is None:
            self.listener_thread = threading.Thread(target=self._listener, daemon=True)
            self.listener_thread.start()

    def send_child_message(self, message):
        self.det_parent_conn.send(message)

    def send_parent_message(self, message):
        self.det_child_conn.send(message)

    @Slot(dict)
    def recive_message(self, message):
        try:
            self.recive_queue.put(message)
        except Exception as e:
            logger.exception("指令传递异常")

    def close(self):
        self.worker.close()


class DetectServiceSingleton:
    """检测服务单例类"""

    _instance_lock = threading.Lock()
    _instance = None
    _initialized = False

    _detect_service: DetectService = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            with cls._instance_lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._detect_service = DetectService()
                    cls._initialized = True
        return cls._instance

    @property
    def service(self):
        """获取Service1实例"""
        if not self._initialized:
            raise RuntimeError("DetectServiceSingleton not initialized")
        return self._detect_service

    @classmethod
    def destory(cls):
        """重置单例（主要用于测试）"""
        with cls._instance_lock:
            if cls._detect_service is not None:
                cls._detect_service.destory()
            cls._detect_service = None
            cls._instance = None
            cls._initialized = False
