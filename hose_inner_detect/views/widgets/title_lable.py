from PySide6.QtCore import QRect
from PySide6.QtWidgets import QLabel


class MultipleClicksLable(QLabel):
    """
    多次点击事件
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.btn_click_times = 0
        self.ok_event = None

    def Set_OK_event(self, ok_event):
        self.ok_event = ok_event

    def mousePressEvent(self, event):
        self.btn_click_times += 1
        if self.btn_click_times >= 5:
            if self.ok_event:
                self.ok_event()
            self.btn_click_times = 0
