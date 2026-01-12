from math import sqrt

from PySide6.QtCore import QSize, Qt, QRect, QPoint, QEvent, QLineF
from PySide6.QtGui import QIcon, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QDialog, QMessageBox, QStyledItemDelegate, QWidget, QMainWindow, QLabel, QScrollArea

from config.config import SYS_COMPANY, SYS_PRODUCT, SYS_ICON
from core.services.config_service import ConfigServiceSingleton
from views.vvms.base_vm import BaseViewModel


class SampleDialog(QDialog):
    """
    自定义弹窗
    """

    def __init__(self, title: str = f"{SYS_COMPANY}{SYS_PRODUCT}", parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.setWindowTitle(title)
        self.setWindowIcon(QIcon(SYS_ICON))

        self.vm: BaseViewModel = None

    def _dialog(self):
        if self.vm is not None:
            self.vm.dialog_msg.connect(self._dialog_show)

    def _dialog_show(self, data: dict):
        _ty = data.get("type")
        _msg = data.get("msg")
        if _ty == "warning":
            QMessageBox().warning(self, "警告", _msg)
        elif _ty == "information":
            QMessageBox().information(self, "提示", _msg)
        elif _ty == "about":
            QMessageBox().about(self, "关于", _msg)


class SampleDialogWindow(QMainWindow):
    """
    自定义模态弹窗窗口
    """

    def __init__(self, title=f"{SYS_COMPANY}{SYS_PRODUCT}", parent=None):
        super(SampleDialogWindow, self).__init__(parent)
        self.setupUi(self)
        self.setWindowIcon(QIcon(SYS_ICON))
        self.setWindowTitle(title)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)  # 关闭时自动删除
        self.setWindowModality(Qt.WindowModality.ApplicationModal)  # 应用级模态
        """居中显示窗口"""
        frame = self.frameGeometry()
        center_point = self.screen().availableGeometry().center()
        frame.moveCenter(center_point)
        self.move(frame.topLeft())

        self.vm: BaseViewModel = None

    def keyPressEvent(self, event):
        """重写按键事件处理"""
        if event.key() == Qt.Key_Escape:
            self.close()  # 按下Esc时关闭窗口
        super().keyPressEvent(event)  # 保持其他按键的默认行为

    def _dialog(self):
        if self.vm is not None:
            self.vm.dialog_msg.connect(self._dialog_show)

    def _dialog_show(self, data: dict):
        _ty = data.get("type")
        _msg = data.get("msg")
        if _ty == "warning":
            QMessageBox().warning(self, "警告", _msg)
        elif _ty == "information":
            QMessageBox().information(self, "提示", _msg)
        elif _ty == "about":
            QMessageBox().about(self, "关于", _msg)


class SampleMainWindow(QMainWindow):
    """
    主窗口,统一设置logo、title
    """

    def __init__(self):
        super(SampleMainWindow, self).__init__()
        self.setupUi(self)
        self.setWindowIcon(QIcon(SYS_ICON))
        self.setWindowTitle(f"{SYS_COMPANY}{SYS_PRODUCT}")
        self._config_service = ConfigServiceSingleton().service
        self._config_service.full_window.valueChanged.connect(self.show)
        self.vm: BaseViewModel = None

    def _dialog(self):
        if self.vm is not None:
            self.vm.dialog_msg.connect(self._dialog_show)

    def _dialog_show(self, data: dict):
        _ty = data.get("type")
        _msg = data.get("msg")
        if _ty == "warning":
            QMessageBox().warning(self, "警告", _msg)
        elif _ty == "information":
            QMessageBox().information(self, "提示", _msg)
        elif _ty == "about":
            QMessageBox().about(self, "关于", _msg)

    def show(self):
        if self._config_service.full_window.data:
            self.showFullScreen()
        else:
            super().showNormal()


class ShowFullWindow(QWidget):
    """
    图片全屏显示
    """

    def __init__(self, pixmap):
        super().__init__()
        self.setWindowIcon(QIcon(SYS_ICON))
        self.setWindowTitle("图片显示")
        # 定义接受触摸
        self.setAttribute(Qt.WA_AcceptTouchEvents)

        self.touchPointList = []
        self.firstTouch = QPoint(0, 0)
        self.secondTouch = QPoint(0, 0)
        self.resize(1920, 1080)
        self.scaled_img = pixmap
        self.image_width = self.scaled_img.width()
        self.image_height = self.scaled_img.height()
        self.point = QPoint(round((self.width() - self.scaled_img.width()) / 2), round((self.height() - self.scaled_img.height()) / 2))
        # self.point = QPoint(0, 0)
        self.start_pos = None
        self.end_pos = None
        self.left_click = False
        self.scale = 1
        # 安装过滤器
        self.installEventFilter(self)

    # 事件过滤器
    def eventFilter(self, obj, e):
        if obj == self:
            if e.type() == QEvent.TouchUpdate:
                self.touchUpdateEvent(e)
                return False
            elif e.type() == QEvent.TouchEnd:
                self.firstTouch = QPoint(0, 0)
                self.secondTouch = QPoint(0, 0)
                return False
            else:
                return False

    # 触摸更新
    def touchUpdateEvent(self, e):
        if len(e.touchPoints()) == 2:
            self.touchPointList = e.touchPoints()
            # 四点缩放处理，大于90度
            x1 = self.touchPointList[0].pos().x() - self.firstTouch.x()
            y1 = self.touchPointList[0].pos().y() - self.firstTouch.y()
            x2 = self.touchPointList[1].pos().x() - self.secondTouch.x()
            y2 = self.touchPointList[1].pos().y() - self.secondTouch.y()
            A = x1 * x2 + y1 * y2
            B = sqrt((pow(x1, 2) + pow(y1, 2)) * (pow(x2, 2) + pow(y2, 2)))
            if B > 0:
                cos = A / B
            else:
                cos = 1
            if cos < 0:
                startLine = QLineF(self.firstTouch, self.secondTouch).length()
                endLine = QLineF(self.touchPointList[0].pos(), self.touchPointList[1].pos()).length()
                self.scale = endLine / startLine
            # 获取鼠标的坐标
            mouse_x = round(self.touchPointList[0].pos().x() + self.touchPointList[1].pos().x()) / 2
            mouse_y = round(self.touchPointList[0].pos().y() + self.touchPointList[1].pos().y()) / 2
            # 图片没有超过窗口大小，沿着图片的中心进行放缩，超过了沿着鼠标位置进行放缩
            if self.scaled_img.width() * 0.2 < self.image_width < self.scaled_img.width() * 5:
                x_scale = (mouse_x - self.point.x()) / self.image_width
                y_scale = (mouse_y - self.point.y()) / self.image_height
                self.point = QPoint(self.point.x() + int((1 - self.scale) * self.image_width * x_scale), self.point.y() + int((1 - self.scale) * self.image_height * y_scale))
            # 放大缩小后的图片宽高
            self.image_width = self.image_width * self.scale
            self.image_height = self.image_height * self.scale
            # 自适应显示
            self.adjustSize()
            self.update()
            self.firstTouch = self.touchPointList[0].pos()
            self.secondTouch = self.touchPointList[1].pos()

    # 鼠标滚动事件
    def wheelEvent(self, e):
        self.scale = 1
        # 返回QPoint对象，为滚轮转过的数值，单位为1/8度
        angle = e.angleDelta() / 8
        angleY = angle.y()
        # 获取当前鼠标相对于view的位置
        if angleY > 0:
            self.scale *= 1.1
        else:  # 滚轮下滚
            self.scale *= 0.9
        # 获取鼠标的坐标
        mouse_x, mouse_y = e.pos().x(), e.pos().y()
        # 图片没有超过窗口大小，沿着图片的中心进行放缩，超过了沿着鼠标位置进行放缩
        if self.scaled_img.width() * 0.2 < self.image_width < self.scaled_img.width() * 5:
            x_scale = (mouse_x - self.point.x()) / self.image_width
            y_scale = (mouse_y - self.point.y()) / self.image_height
            self.point = QPoint(self.point.x() + int((1 - self.scale) * self.image_width * x_scale), self.point.y() + int((1 - self.scale) * self.image_height * y_scale))
        # 放大缩小后的图片宽高
        self.image_width = self.image_width * self.scale
        self.image_height = self.image_height * self.scale
        # 自适应显示
        self.adjustSize()
        self.update()

    def mouseMoveEvent(self, e):
        if self.left_click:
            self.end_pos = e.pos() - self.start_pos
            self.point = self.point + self.end_pos
            self.start_pos = e.pos()
            self.update()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.left_click = True
            self.start_pos = e.pos()

    def mouseReleaseEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.left_click = False

    # 绘图事件
    def paintEvent(self, e):
        if self.scaled_img is not None:
            painter = QPainter()
            painter.begin(self)
            self.image_width = max(min(self.image_width, self.scaled_img.width() * 5), self.scaled_img.width() * 0.2)
            self.image_height = max(min(self.image_height, self.scaled_img.height() * 5), self.scaled_img.height() * 0.2)
            # painter.scale(self.scale, self.scale)
            rect = QRect(round(self.point.x()), round(self.point.y()), round(self.image_width), round(self.image_height))
            painter.drawPixmap(rect, self.scaled_img)
            painter.end()


class CropImgLabel(QLabel):
    def __init__(self, pixmap_height=0, parent=None):
        super(CropImgLabel, self).__init__(parent)
        self.pixmap_height = pixmap_height
        self.x0 = 0
        self.y0 = 100
        self.x = 100
        self.y = 20
        self.flag = False  # 拖动
        self.beforeX = 0
        self.beforeY = 0
        self.enter = False  # 是否进行拖拽放大缩小，坐标点在标注框的左边
        self.setAlignment(Qt.AlignTop)
        # 设置控件尺寸
        self.resize(600, 900)
        self.scroll_enabled = False

    # 鼠标点击事件
    def mousePressEvent(self, event):
        self.flag = True
        self.beforeX = event.x()
        self.beforeY = event.y()
        if (self.x0 + self.x - 50) < event.x() < (self.x0 + self.x + 50) and (self.y0 + self.y - 50) < event.y() < (self.y0 + self.y + 50):
            self.enter = True
            self.flag = False

    # 鼠标释放事件
    def mouseReleaseEvent(self, event):
        self.beforeX = 0
        self.beforeY = 0
        self.flag = False
        self.enter = False
        self.setCursor(Qt.ArrowCursor)

    def enterEvent(self, event):
        self.setMouseTracking(True)  # 启用鼠标跟踪
        super().enterEvent(event)

    # 鼠标移动事件
    def mouseMoveEvent(self, event):
        if self.x0 < event.x() < self.x0 + self.x and self.y0 < event.y() < self.y0 + self.y:
            self.scroll_enabled = True
        else:
            self.scroll_enabled = False
        if self.enter:
            self.setCursor(Qt.SizeFDiagCursor)
            stepX = event.x() - self.beforeX
            stepY = event.y() - self.beforeY
            self.x = self.x + stepX
            self.y = self.y + stepY
            if self.x > 600:
                self.x = 600
        if self.flag and self.scroll_enabled:
            self.setCursor(Qt.SizeAllCursor)
            self.y0 = self.y0 + (event.y() - self.beforeY)
            self.x0 = self.x0 + (event.x() - self.beforeX)
            if self.y0 < 0:
                self.y0 = 0
            if self.x0 < 0:
                self.x0 = 0
            elif self.x0 > 600 - self.x:
                self.x0 = 600 - self.x
        self.update()
        self.beforeX = event.x()
        self.beforeY = event.y()

    # 绘制事件
    def paintEvent(self, event):
        super().paintEvent(event)
        rect = QRect(round(self.x0), round(self.y0), round(self.x), round(self.y))
        painter = QPainter(self)
        painter.setPen(QPen(Qt.red, 1, Qt.SolidLine))
        painter.drawRect(rect)

    def move_label(self, dx, dy):
        self.x0 += dx
        self.y0 += dy
        self.x0 = min(max(self.x0, 0), self.width() - self.x)
        self.y0 = min(max(self.y0, 0), self.height() - self.y)
        self.update()

    def resize_label(self, w, h):
        self.x = max(min(w, self.width()), 15)
        self.y = max(min(h, self.height()), 15)
        self.update()


class CustomScrollArea(QScrollArea):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.resize(610, 910)

    def wheelEvent(self, event):
        if self.widget() and hasattr(self.widget(), "scroll_enabled"):
            if self.widget().scroll_enabled:
                var = event.ignore
                return
        super().wheelEvent(event)


class ColorScrollArea(QScrollArea):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(parent.width(), parent.height())


class ThumbnailDelegate(QStyledItemDelegate):
    """
    图片显示单元格组件
    """

    def __init__(self, parent=None):
        super().__init__(parent)

    def paint(self, painter, option, index):
        if index.data() and index.column() == 3:
            pixmap = QPixmap(index.data())
            if not pixmap.isNull():
                # 计算裁剪后的图片大小
                cropped_size = self.calculate_cropped_size(option.rect.size(), pixmap.size())

                # 计算图片在单元格中的位置
                x = option.rect.x() + (option.rect.width() - cropped_size.width()) // 2
                y = option.rect.y() + (option.rect.height() - cropped_size.height()) // 2
                # 绘制裁剪后的图片
                painter.drawPixmap(x, y, cropped_size.width(), cropped_size.height(), pixmap)
        else:
            super().paint(painter, option, index)

    def sizeHint(self, option, index):
        if index.data() and index.column() == 3:
            pixmap = QPixmap(index.data())
            if not pixmap.isNull():
                # 计算裁剪后的图片大小
                cropped_size = self.calculate_cropped_size(option.rect.size(), pixmap.size())
                return QSize(cropped_size.width(), cropped_size.height())

        return super().sizeHint(option, index)

    def calculate_cropped_size(self, container_size, image_size):
        container_ratio = container_size.width() / container_size.height()
        image_ratio = image_size.width() / image_size.height()

        if container_ratio < image_ratio:
            width = container_size.width()
            height = int(width / image_ratio)
        else:
            height = container_size.height()
            width = int(height * image_ratio)

        return QSize(width, height)
