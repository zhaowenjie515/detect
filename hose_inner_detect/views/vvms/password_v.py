from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QMessageBox
from views.ui.password import Ui_PWDWindow
from views.widgets.component import SampleDialog


class PWDWindow(SampleDialog, Ui_PWDWindow):
    """
    验证窗口
    """

    def __init__(self, *args, **kwargs):
        super(PWDWindow, self).__init__(title="验证", *args, **kwargs)

        self._init_ui()

    def _init_ui(self):
        self.btn_confirm.clicked.connect(lambda: self._check(self.lineEdit.text()))
        # 使用 QTimer 延迟设置焦点
        QTimer.singleShot(0, self.lineEdit.setFocus)

    def _check(self, password):
        if password != "rank":
            QMessageBox.warning(self, "错误", "密码输入错误", QMessageBox.StandardButton.Ok)
            self.lineEdit.clear()
        else:
            self.accept()
