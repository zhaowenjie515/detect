from PySide6.QtCore import Signal, QObject
from PySide6.QtWidgets import QApplication


class LanuageLoader(QObject):
    theme_changed = Signal(str)

    def __init__(self, app: QApplication):
        super().__init__()
        self.app = app
        self.lanuage = "zh_CN"

        # TODO 实现全局语言切换Loader
