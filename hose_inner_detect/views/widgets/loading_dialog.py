from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QGraphicsOpacityEffect, QWidget
from PySide6.QtCore import QSize, Qt, QPropertyAnimation, QTimer, QParallelAnimationGroup, QEasingCurve
from PySide6.QtGui import QMovie, QPainter, QColor


class LoadingDialog(QDialog):
    def __init__(self, parent=None, message="加载中..."):
        super().__init__(parent)
        self.setWindowTitle("请稍候")
        self.setWindowModality(Qt.WindowModality.NonModal)
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)

        # 创建蒙层
        self.overlay = OverlayWidget(parent) if parent else None
        if parent:
            parent.installEventFilter(self)  # 监听父窗口事件
            parent.destroyed.connect(self._parent_destroyed)  # 父窗口销毁时关闭加载框

        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # 样式表
        self.setStyleSheet(
            """
            QDialog {
                background-color: rgba(255, 255, 255, 230);
                border-radius: 10px;
                border: 1px solid #ddd;
            }
            QLabel#message {
                font-size: 14px;
                color: #444;
                font-weight: 500;
            }
            QProgressBar {
                border: 1px solid #bbb;
                border-radius: 4px;
                text-align: center;
                background-color: #f5f5f5;
                height: 8px;
            }
            QProgressBar::chunk {
                background-color: #2196F3;
                border-radius: 4px;
            }
        """
        )

        # 加载动画
        self.movie = QMovie(":/icons/resources/pic/loading.gif")
        self.loading_label = QLabel()
        self.loading_label.setMovie(self.movie)
        self.loading_label.setFixedSize(QSize(160, 160))
        self.loading_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.loading_label.setScaledContents(True)
        self.movie.start()

        # 消息文本
        self.message_label = QLabel(message)
        self.message_label.setStyleSheet("color: white;font: 16px;font-weight: 500;")
        self.message_label.setObjectName("message")
        self.message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(self.loading_label)
        layout.addWidget(self.message_label)

        self.setLayout(layout)

        # 动画效果
        self.opacity_effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity_effect)
        self.opacity_effect.setOpacity(0)

        self.animation_group = QParallelAnimationGroup(self)

        # 淡入动画
        fade_in = QPropertyAnimation(self.opacity_effect, b"opacity")
        fade_in.setDuration(300)
        fade_in.setStartValue(0)
        fade_in.setEndValue(1)
        fade_in.setEasingCurve(QEasingCurve.OutQuad)

        self.animation_group.addAnimation(fade_in)

        # 自动关闭定时器
        self.close_timer = QTimer(self)
        self.close_timer.timeout.connect(self.close)

    def _parent_destroyed(self):
        """父对象被销毁时的处理"""
        self._safe_close()

    def _safe_close(self):
        """安全关闭方法"""
        if self.movie:
            self.movie.stop()
        self.overlay.close()
        self.close()

    def showEvent(self, event):
        """显示时触发动画和蒙层"""
        if self.overlay:
            self.overlay.show()
            self.overlay.raise_()
            self.raise_()
        self.animation_group.start()
        super().showEvent(event)

    def closeEvent(self, event):
        """关闭时隐藏蒙层"""
        self._safe_close()
        super().closeEvent(event)


class OverlayWidget(QWidget):
    """蒙层控件"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, False)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint)
        self.resize(parent.size())

    def paintEvent(self, event):
        """绘制半透明蒙层"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), QColor(0, 0, 0, 120))

    def showEvent(self, event):
        """显示时置于顶层"""
        self.raise_()
        super().showEvent(event)
