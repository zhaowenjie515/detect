from PySide6.QtCore import Slot
from PySide6.QtWidgets import QPushButton
from utils.style_loader import StyleLoader


class ThemeController:
    def __init__(self, style_loader: StyleLoader):
        self.style_loader = style_loader

    def setup_theme_toggle(self, button: QPushButton):
        """绑定主题切换按钮"""
        button.clicked.connect(self.toggle_theme)
        button.setText(f"Toggle Theme ({self.style_loader.current_theme})")

    @Slot()
    def toggle_theme(self):
        """切换亮色/暗黑主题"""
        new_theme = "light" if self.style_loader.current_theme == "dark" else "dark"
        self.style_loader.load_theme(new_theme)
