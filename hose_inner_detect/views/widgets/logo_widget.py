from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPixmap
from PySide6.QtWidgets import QWidget

from config.config import SYS_PRODUCT


class LogoWidget(QWidget):
    """
    点击标签
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.logo = QPixmap(":/icons/resources/pic/rank_ai.png").scaled(250, 250, Qt.AspectRatioMode.KeepAspectRatio)
        self.product_name = SYS_PRODUCT
        self.btn_click_times = 0
        self.ok_event = None

    def set_ok_event(self, event):
        self.ok_event = event

    def paintEvent(self, event):
        # 创建 QPainter 对象
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)  # 抗锯齿

        # 绘制背景
        # painter.setBrush(QBrush(QColor("#e5e5e5")))  # 背景颜色
        painter.setPen(Qt.PenStyle.NoPen)  # 无边框
        painter.drawRoundedRect(self.rect(), 5, 5)  # 圆角矩形

        # 绘制边框
        # painter.setPen(QPen(QColor(180, 180, 180), 1))  # 边框颜色和宽度
        painter.setBrush(Qt.BrushStyle.NoBrush)  # 无填充
        painter.drawRoundedRect(self.rect(), 5, 5)  # 圆角矩形

        # 设置透明度
        painter.setOpacity(1.0)  # 透明度范围为0.0（完全透明）到1.0（完全不透明）

        # 设置文字颜色
        painter.setPen(QColor(68, 206, 246))  # 使用 #44cef6 对应的 RGB 颜色

        # 计算水印位置（居中）
        x = 20
        y = (self.height() - self.logo.height()) // 2

        # 绘制水印
        painter.drawPixmap(x, y, self.logo)

        painter.setOpacity(1.0)

        # 获取字体高度和宽度
        # 设置字体
        product_font = QFont("Arial", 20, QFont.Weight.Bold)
        font_metrics = QFontMetrics(product_font)
        line_height = font_metrics.height()  # 单行文本高度
        # 计算产品名称的水平居中位置

        painter.setFont(product_font)

        # 计算文本位置
        text_x = x + self.logo.width() + 10  # 文本起始 X 坐标
        text_y = (self.height() - line_height) // 2  # 文本起始 Y 坐标

        # 绘制产品名称（换行）
        painter.setFont(product_font)
        painter.drawText(text_x, text_y, self.width() - text_x, line_height, Qt.AlignmentFlag.AlignCenter, self.product_name[:10])

    def mousePressEvent(self, event):
        self.btn_click_times += 1
        if self.btn_click_times >= 5:
            if self.ok_event is not None:
                self.ok_event()
            self.btn_click_times = 0
