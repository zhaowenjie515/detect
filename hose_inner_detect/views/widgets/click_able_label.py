from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import QLabel


class ClickableLabel(QLabel):
    """
    点击标签
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.ok_event = None
        self.timer = QTimer(self)
        self._clicked = False
        # self.setScaledContents(True)

    def SetClickEvent(self, event):
        self.ok_event = event

    def mouseReleaseEvent(self, ev):
        super().mouseReleaseEvent(ev)
        if self._clicked and self.ok_event:
            self.ok_event()
        self.timer.stop()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.ok_event()
            self._clicked = True
            self.timer.start(200)
            self.timer.setSingleShot(True)
            self.timer.timeout.connect(self._reset_slider_clicked)

    def _reset_slider_clicked(self):
        self._clicked = False
