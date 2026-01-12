from PySide6.QtCore import Signal, QObject


class WindowManager(QObject):
    _instance = None
    data_updated = Signal(str)  # 数据更新信号

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if not self._initialized:
            super().__init__()
            self._initialized = True

    def send_data_to_all(self, data: str):
        """向所有窗口广播数据"""
        self.data_updated.emit(data)
