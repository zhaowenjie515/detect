from PySide6.QtWidgets import QLabel
from PySide6.QtGui import QPixmap, QPainter, QWheelEvent, QMouseEvent
from PySide6.QtCore import Qt, QPointF, QRectF, Signal, QSize, QSizeF
from PySide6.QtWidgets import QLabel, QSizePolicy


class ImageLabel(QLabel):
    """支持缩放、拖动、双击重置和居中显示的图片组件"""

    zoomChanged = Signal(float)
    doubleClicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._source_pixmap = None  # 原始图像
        self._display_pixmap = None  # 当前显示的图像
        self._scale = 1.0
        self._offset = QPointF(0, 0)
        self._drag_start = None
        self._last_click_time = 0

        # 高质量渲染配置
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setMouseTracking(True)
        self.setMinimumSize(100, 100)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def setPixmap(self, pixmap: QPixmap):
        """设置原始图像并重置视图"""
        self._source_pixmap = pixmap
        self._update_display_pixmap()
        self.resetView()

    def _update_display_pixmap(self):
        """根据当前缩放比例生成高质量显示图像"""
        if self._source_pixmap is None:
            return

        if self._scale <= 1.0:
            # 缩小或原尺寸：直接使用原图
            self._scale = 1.0
            self._display_pixmap = self._source_pixmap
        else:
            # 放大时使用高质量缩放算法
            source_size = self._source_pixmap.size()
            target_size = QSize(int(source_size.width() * self._scale), int(source_size.height() * self._scale))

            # 使用平滑转换生成高质量放大图像
            self._display_pixmap = self._source_pixmap.scaled(target_size, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)

    def resetView(self):
        """重置视图到初始居中状态"""
        if self._source_pixmap:
            self._scale = 1.0
            self._update_display_pixmap()
            self._updateOffsetForCenter()
            self.update()
            self.zoomChanged.emit(self._scale)

    def _updateOffsetForCenter(self):
        """计算使图片居中的偏移量"""
        if self._display_pixmap:
            view_size = self.size()
            img_size = self._display_pixmap.size()
            self._offset = QPointF((view_size.width() - img_size.width()) / 2, (view_size.height() - img_size.height()) / 2)

    def wheelEvent(self, event: QWheelEvent):
        """改进的鼠标滚轮缩放（保持高质量）"""
        if self._source_pixmap is None:
            return

        # 计算缩放前后的鼠标相对位置
        mouse_pos = event.position()
        old_img_pos = (mouse_pos - self._offset) / self._scale

        # 计算新缩放比例
        delta = event.angleDelta().y()
        zoom_factor = 1.1 if delta > 0 else 0.9
        new_scale = max(0.1, min(5.0, self._scale * zoom_factor))  # 限制最大放大5倍

        # 更新状态
        self._scale = new_scale
        self._update_display_pixmap()
        self._offset = mouse_pos - old_img_pos * self._scale

        self.update()
        self.zoomChanged.emit(self._scale)
        event.accept()

    def paintEvent(self, event):
        """高质量绘制方法"""
        if not self._display_pixmap:
            super().paintEvent(event)
            return

        painter = QPainter(self)
        painter.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform | QPainter.RenderHint.LosslessImageRendering)

        # 计算绘制区域
        target_rect = QRectF(self._offset, QSizeF(self._display_pixmap.size()))

        # 高质量绘制
        painter.drawPixmap(target_rect, self._display_pixmap, QRectF(self._display_pixmap.rect()))
        painter.drawText(10, 20, f"缩放: {self._scale:.2f}x")

    # 以下鼠标事件处理保持不变...
    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            current_time = event.timestamp()
            if current_time - self._last_click_time < 300:
                self.resetView()
                self.doubleClicked.emit()
            self._last_click_time = current_time

            if self._source_pixmap:
                self._drag_start = event.position()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent):
        if self._drag_start is not None and self._source_pixmap:
            delta = event.position() - self._drag_start
            self._offset += delta
            self._drag_start = event.position()
            self.update()
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_start = None
        super().mouseReleaseEvent(event)

    def resizeEvent(self, event):
        """窗口大小变化时保持居中"""
        self._updateOffsetForCenter()
        super().resizeEvent(event)
