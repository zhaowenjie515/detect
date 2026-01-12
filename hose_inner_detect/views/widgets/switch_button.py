from PySide6.QtCore import Property, Qt, QPropertyAnimation, QEasingCurve, QRect, QPoint
from PySide6.QtGui import QPainter, QColor, QBrush, QPen
from PySide6.QtWidgets import QCheckBox


class SwitchButton(QCheckBox):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.btn_type = 0
        self.setCursor(Qt.CursorShape.PointingHandCursor)  # 设置鼠标样式
        self._slider_position = 0  # 滑块位置
        self._animation = QPropertyAnimation(self, b"slider_position")  # 动画
        self._animation.setDuration(200)  # 动画时长
        self._animation.setEasingCurve(QEasingCurve.Type.InOutQuad)  # 动画曲线

        # 连接状态变化信号
        self.stateChanged.connect(self._start_animation)

        # 悬停状态
        self._is_hovered = False

    @Property(int)  # 定义属性，用于动画
    def slider_position(self):
        return self._slider_position

    @slider_position.setter
    def slider_position(self, value):
        self._slider_position = value
        self.update()  # 更新绘制

    def SetDrawType(self, value=0):
        self.btn_type = value
        self.update()

    def _start_animation(self):
        # 根据状态设置动画目标值
        if self.isChecked():
            self._animation.setEndValue(self.width() - self.height())
        else:
            self._animation.setEndValue(0)
        self._animation.start()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)  # 抗锯齿

        # 绘制背景（槽）
        bg_color = QColor("#44cef6" if self.isChecked() else "#363636")
        if self._is_hovered:
            bg_color = bg_color.lighter(120)  # 悬停时背景变亮

        # 设置边框样式
        border_color = QColor("#b4b4b4")  # 白色边框
        border_width = 1  # 边框宽度

        # 绘制背景（带边框）
        painter.setPen(QPen(border_color, border_width))
        painter.setBrush(QBrush(bg_color))
        _rect = QRect(border_width // 2, border_width // 2, self.width() - border_width, self.height() - border_width)

        if self.btn_type == 0:
            painter.drawRoundedRect(_rect, 6, 6)  # 绘制矩形槽
        else:
            painter.drawRoundedRect(_rect, self.height() // 2, self.height() // 2)

        # 绘制滑块
        slider_color = QColor("#ffffff")
        if self._is_hovered:
            slider_color = slider_color.darker(110)  # 悬停时滑块变暗

        slider_width = self.height()  # 滑块宽度与高度相同
        slider_rect = QRect(self._slider_position + border_width // 2, border_width // 2, slider_width - border_width, self.height() - border_width)

        # 去除滑块边框
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(slider_color))

        if self.btn_type == 0:
            painter.drawRoundedRect(slider_rect, 5, 5)  # 绘制矩形滑块
        else:
            painter.drawEllipse(slider_rect)

    def hitButton(self, pos: QPoint) -> bool:
        # 自定义点击检测逻辑，支持圆角区域
        radius = self.height() // 2
        if pos.x() < radius or pos.x() > self.width() - radius:
            dx = pos.x() - radius if pos.x() < radius else pos.x() - (self.width() - radius)
            dy = pos.y() - radius
            if dx * dx + dy * dy > radius * radius:
                return False  # 点击在圆角外
        return True  # 点击在有效区域内

    def enterEvent(self, event):
        # 鼠标进入控件区域
        self._is_hovered = True
        self.update()  # 触发重绘
        super().enterEvent(event)

    def leaveEvent(self, event):
        # 鼠标离开控件区域
        self._is_hovered = False
        self.update()  # 触发重绘
        super().leaveEvent(event)
