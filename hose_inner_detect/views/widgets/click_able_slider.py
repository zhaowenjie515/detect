from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import QSlider, QStyleOptionSlider, QStyle


class ClickableSlider(QSlider):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.timer = QTimer(self)
        self.slider_clicked = False

    def mouseReleaseEvent(self, ev):
        super().mouseReleaseEvent(ev)
        if self.slider_clicked:
            self.valueChanged.emit(self.value())
        self.timer.stop()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            opt = QStyleOptionSlider()
            self.initStyleOption(opt)

            style = self.style()
            control = QStyle.ComplexControl.CC_Slider
            sub_control = QStyle.SubControl.SC_SliderHandle

            # 获取滑块矩形区域
            handle_rect = style.subControlRect(control, opt, sub_control, self)
            if handle_rect.contains(event.pos()):
                self.slider_clicked = True
                self.timer.start(100)
                self.timer.setSingleShot(True)
                self.timer.timeout.connect(self._reset_slider_clicked)
        super().mousePressEvent(event)

    def _reset_slider_clicked(self):
        self.slider_clicked = False
        self.timer.stop()
