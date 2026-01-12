from PySide6.QtWidgets import QApplication, QPushButton
import cv2

from utils.style_loader import StyleLoader
from views.vvms.main_v import MainWindow
from views.vvms.option_color_v import OptionColorWindow


if __name__ == "__main__":
    app = QApplication([])
    with open(f"config/styles/light.qss", "r", encoding="utf-8") as f:
        app.setStyleSheet(f.read())

    # button = QPushButton("点击我")
    # button.setFixedSize(100, 100)
    # button.show()

    # global flg
    # flg = True

    # def change_name():
    #     global flg
    #     button.setObjectName("photoOnce_pause" if flg else "photoOnce")
    #     flg = not flg
    #     # button.update()
    #     # button.style().unpolish(button)  # 刷新样式
    #     button.style().polish(button)

    # button.clicked.connect(change_name)
    style_loader = StyleLoader(app)
    style_loader.load_theme("light")
    # mainWindow = MainWindow(style_loader)
    # mainWindow.show()
    template = cv2.imread(r"D:\pyside6-project-template\Image\1_250225195243.png")
    OptionColorWindow(template).show()

    app.exec()
