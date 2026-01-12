from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QPushButton


class LongClickButton(QPushButton):
    def __init__(self, *args, **kwargs):
        super(LongClickButton, self).__init__(*args, **kwargs)

        self.setMouseTracking(True)
        self.timer = QTimer(self)
        self.timer.setInterval(100)  # 设置长按阈值（毫秒）
        self.timer.timeout.connect(lambda: self.click())

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.timer.start()  # 启动计时器
        super(LongClickButton, self).mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.timer.stop()  # 停止计时器
        super(LongClickButton, self).mouseReleaseEvent(event)
