from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QMessageBox
from core.services.auth_service import AuthService
from views.ui.active import Ui_ActiveWindow
from views.widgets.component import SampleDialog


class ActiveWindow(SampleDialog, Ui_ActiveWindow):
    """
    激活码窗口
    """

    def __init__(self, *args, **kwargs):
        super(ActiveWindow, self).__init__("永久激活", *args, **kwargs)
        self.pemanent = False
        self._init_ui()

    def _init_ui(self):
        self.btn_confirm.clicked.connect(lambda: self._check(self.lineEdit.text()))
        # 使用 QTimer 延迟设置焦点
        QTimer.singleShot(0, self.lineEdit.setFocus)

    def _check(self, code):
        self.pemanent = AuthService.permanent(code)
        if self.pemanent:
            QMessageBox().information(self.parent(), "恭喜", "此设备已永久激活", QMessageBox.StandardButton.Ok)
            self.lineEdit.clear()
            self.accept()
        else:
            QMessageBox().warning(self, "错误", "激活码错误!", QMessageBox.StandardButton.Ok)
