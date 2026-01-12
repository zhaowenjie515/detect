from PySide6.QtCore import Signal, QObject
from PySide6.QtWidgets import QApplication


class StyleLoader(QObject):
    theme_changed = Signal(str)  # 主题变更信号

    def __init__(self, app: QApplication):
        super().__init__()
        self.app = app
        self.current_theme = "dark"

    def load_theme(self, theme_name: str):
        """动态加载主题文件"""
        try:
            with open(f"config/styles/{theme_name}.qss", "r", encoding="utf-8") as f:
                self.app.setStyleSheet(f.read())
            self.current_theme = theme_name
            self.theme_changed.emit(theme_name)  # 通知所有窗口
        except FileNotFoundError:
            print(f"Theme file '{theme_name}.qss' not found!")
