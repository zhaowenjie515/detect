import sys
from PySide6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QPushButton

from views.widgets.image_label import ImageLabel
from PySide6.QtGui import QPainter
from PySide6.QtCore import Qt


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Image Viewer")
        self.setGeometry(100, 100, 800, 600)

        # 创建组件
        self.image_label = ImageLabel()
        btn_load = QPushButton("Load Image")
        btn_reset = QPushButton("Reset View")

        # 布局
        layout = QVBoxLayout()
        layout.addWidget(btn_load)
        layout.addWidget(btn_reset)
        layout.addWidget(self.image_label)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        # 信号连接
        btn_load.clicked.connect(self.load_image)
        btn_reset.clicked.connect(self.image_label.resetView)
        self.image_label.zoomChanged.connect(lambda z: self.setWindowTitle(f"Zoom: {z:.2f}x"))

    def load_image(self):
        """加载测试图片"""
        from PySide6.QtGui import QPixmap

        pixmap = QPixmap(800, 600)
        pixmap.fill(Qt.white)

        # 绘制测试图形
        painter = QPainter(pixmap)
        painter.setBrush(Qt.blue)
        painter.drawEllipse(100, 100, 200, 200)
        painter.setBrush(Qt.red)
        painter.drawRect(400, 300, 200, 150)
        painter.end()

        self.image_label.setPixmap(QPixmap("D:\公司\无锡欣润.png"))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
