from PySide6 import QtCore
from PySide6.QtCore import QDateTime, QLocale, QTranslator
from PySide6.QtWidgets import QApplication, QMessageBox

# 1. 设置中文区域（必须在加载翻译前设置）
locale = QLocale(QLocale.Chinese)
QLocale.setDefault(locale)


def show_styled_message_box():
    msg = QMessageBox()
    msg.setWindowTitle("美化提示框")
    msg.setText("adadsa")
    msg.setIcon(QMessageBox.Icon.Information)

    msg.setStandardButtons(QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel)
    msg.exec()


if __name__ == "__main__":
    app = QApplication([])
    # 设置中文翻译
    translator = QTranslator()
    # if translator.load(QLocale(), r"E:\conda\envs\lv_detect_pyside6\Lib\site-packages\PySide6\translations\qt_zh_CN.qm"):  # 加载Qt中文翻译文件
    #     app.installTranslator(translator)

    with open(f"config/styles/light.qss", "r", encoding="utf-8") as f:
        app.setStyleSheet(f.read())
    if translator.load(QtCore.QLocale(), "qt_zh_CN.qm", "", QtCore.QLibraryInfo.path(QtCore.QLibraryInfo.LibraryPath.TranslationsPath)):
        app.installTranslator(translator)

    # 设置中文区域
    # QLocale.setDefault(QLocale.Language.Chinese)
    print(QDateTime.currentDateTime().toString("yyyy-MM-dd hh:mm:ss dddd"))
    # 设置中文显示
    # 调用
    # show_custom_dialog()
    show_styled_message_box()

    app.exec()
