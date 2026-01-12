import time
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication

from utils.style_loader import StyleLoader
from views.vvms.main_v import MainWindow
from views.widgets.loading_dialog import LoadingDialog

if __name__ == "__main__":
    app = QApplication([])

    style_loader = StyleLoader(app)
    style_loader.load_theme("light")

    # 创建主界面
    main_window = MainWindow(style_loader)

    # 创建对话框
    loading = LoadingDialog(main_window, "相机加载中...")
    main_window.installEventFilter(loading)

    # 显示对话框
    loading.show()

    # 更新消息（可选）
    # loading.set_message("处理完成，正在保存...")

    # # 自动关闭（可选）
    # loading.auto_close(3000)  # 3秒后自动关闭

    # 自动关闭定时器
    QTimer.singleShot(2000, loading.close)
    # time.sleep(3)

    # 手动关闭
    # loading.close()

    app.exec()
