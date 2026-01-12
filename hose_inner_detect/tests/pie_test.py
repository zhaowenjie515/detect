import random
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget
from views.widgets.pie_chart import PieChartView


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("自定义饼图示例")
        self.resize(800, 600)

        # 创建主部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        # 创建饼图
        self.pie_chart = PieChartView()

        # 设置数据
        data = [("良品", 120), ("不良品", 0)]
        colors = [(0, 176, 80), (255, 6, 43)]

        self.pie_chart.set_data(data, colors)

        def update():
            data = [("良品", random.randint(10, 100)), ("不良品", 0)]
            colors = [(0, 176, 80), (255, 6, 43)]

            self.pie_chart.set_data(data, colors)

        # 定时更新数据
        self.timer = QTimer()
        self.timer.timeout.connect(update)
        self.timer.start(1000)

        # 添加到布局
        layout.addWidget(self.pie_chart)


if __name__ == "__main__":
    app = QApplication([])
    window = MainWindow()
    window.show()
    app.exec()
