from multiprocessing import Pipe, Queue
import threading

from loguru import logger
from PySide6.QtCore import QObject, Signal, Slot

from constants.constant import LISTENER_STOP
from core.workers.plc_worker import PLC_SEND_MSGT_YPE, PLCWorker


class PLCService(QObject):
    signal_received = Signal(int)
    plc_state_update = Signal(bool)

    def __init__(self):
        super().__init__()

        self.recive_queue = Queue()
        self.recive_queue.cancel_join_thread()

        self.plc_parent_conn, self.plc_child_conn = Pipe(True)
        self.worker = PLCWorker(recive_queue=self.recive_queue, send_pipe=self.plc_child_conn)
        self.worker.start()

        self.start_listener()

    def destory(self):
        self.stop_listener()
        self.worker.terminate()
        self.plc_parent_conn.close()
        self.plc_child_conn.close()
        self.recive_queue.close()
        self.worker = None
        self.recive_queue = None
        self.plc_parent_conn = None
        self.plc_child_conn = None

    def _listener(self):
        while True:
            try:
                data = self.plc_parent_conn.recv()
                if data == LISTENER_STOP:
                    break
                msg_type = data.get("type")
                if msg_type == PLC_SEND_MSGT_YPE.PLC_STATE:
                    self.plc_state_update.emit(bool(data.get("value")))
                elif msg_type == PLC_SEND_MSGT_YPE.PLC_SIGNAL:
                    self.signal_received.emit(data.get("index"))
            except Exception as err:
                logger.exception("PLC服务通信异常")

    def start_listener(self):
        _listener_thread = threading.Thread(target=self._listener, daemon=True)
        _listener_thread.start()

    def stop_listener(self):
        self.plc_child_conn.send(LISTENER_STOP)

    def re_init(self):
        self.stop_listener()
        self.plc_state_update.emit(False)

        self.worker.terminate()
        self.recive_queue.close()
        self.plc_parent_conn.close()
        self.plc_child_conn.close()

        self.recive_queue = Queue()
        self.recive_queue.cancel_join_thread()
        self.plc_parent_conn, self.plc_child_conn = Pipe(True)
        self.worker = PLCWorker(recive_queue=self.recive_queue, send_pipe=self.plc_child_conn)
        self.worker.start()

        self.start_listener()

    def send_child_message(self, message):
        self.plc_parent_conn.send(message)

    def send_parent_message(self, message):
        self.plc_child_conn.send(message)

    @Slot(dict)
    def recive_message(self, message):
        try:
            self.recive_queue.put(message, timeout=0.1)
        except Exception as e:
            logger.exception("PLC服务接受消息异常")


class PLCServiceSingleton:
    """PLC服务单例类"""

    _instance_lock = threading.Lock()
    _instance = None
    _initialized = False

    _plc_service: PLCService = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            with cls._instance_lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._plc_service = PLCService(*args, **kwargs)
                    cls._initialized = True
        return cls._instance

    @property
    def service(self):
        """获取Service实例"""
        if not self._initialized:
            raise RuntimeError("PLCServiceSingleton not initialized")
        return self._plc_service

    @classmethod
    def destory(cls):
        """重置单例（主要用于测试）"""
        with cls._instance_lock:
            if cls._plc_service is not None:
                cls._plc_service.destory()
            cls._plc_service = None
            cls._instance = None
            cls._initialized = False
