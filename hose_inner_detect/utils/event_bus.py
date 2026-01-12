from PySide6.QtCore import QObject, Signal


class EventBus(QObject):
    _instance = None

    # 预定义所有可能的事件信号（必须作为类属性）
    event_signal = Signal(bytes, object)  # 通用信号，第一个参数是事件类型，第二个是数据

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._slots = {}  # 存储事件类型到槽函数的映射
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):
            super().__init__()
            self.event_signal.connect(self._handle_event)
            self._slots = {}
            self._initialized = True

    def _handle_event(self, event_type: str, data):
        """内部处理事件分发"""
        if event_type in self._slots:
            for slot in self._slots[event_type]:
                if data is None:
                    slot()
                else:
                    slot(data)

    def publish(self, event_type: str, data=None):
        """发布事件（线程安全）"""
        self.event_signal.emit(event_type, data)

    def subscribe(self, event_type: str, slot, queued=False):
        """订阅事件"""
        if event_type not in self._slots:
            self._slots[event_type] = []

        if slot not in self._slots[event_type]:
            self._slots[event_type].append(slot)

    def unsubscribe(self, event_type: str, slot):
        """取消订阅"""
        if event_type in self._slots and slot in self._slots[event_type]:
            self._slots[event_type].remove(slot)
