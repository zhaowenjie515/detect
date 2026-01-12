import os
import shutil
import time
from datetime import datetime, timedelta

from PySide6.QtWidgets import QMessageBox
from PySide6.QtCore import QThread, Signal, QElapsedTimer

from config.config import SYS_DAYS_OLD, SYS_DRIVE, SYS_SAVE_FOLDER, SYS_THRESHOLD_GB
from views.ui.clean_progress import Ui_CleanProgressWindow
from views.widgets.component import SampleDialog
import utils.my_log as logger


class CleanProgressDialog(SampleDialog, Ui_CleanProgressWindow):
    """清理进度对话框"""

    def __init__(self, *args, **kwargs):
        super().__init__(title="正在清理，请稍候", *args, **kwargs)

        # 自定义设置
        # self.setFixedSize(400, 180)
        # self.setWindowModality(Qt.WindowModality.ApplicationModal)
        # self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint)

        self.freefree_space_gb = 0
        self.avliable = True
        self._finished_handled = False
        self.total_folders = 0

        self._check_space()

    def _check_space(self):
        total, used, free = shutil.disk_usage(SYS_DRIVE)
        self.free_space = free / (1024**3)
        self.avliable = self.free_space > SYS_THRESHOLD_GB

    def _clean(self):
        # 创建并启动清理线程
        self.thread: CleanThread = CleanThread()
        self.thread.progress.connect(self.update_progress)
        self.thread.finished.connect(self.on_finished)
        self.thread.start()

    def exec(self) -> int:
        """执行清理操作"""
        if not self.avliable:
            QMessageBox().warning(
                self.parent(), "磁盘空间不足", f"当前磁盘可用空间：{self.free_space:.2f} GB\n为确保有足够的磁盘空间，系统将清理{SYS_DAYS_OLD}天前的数据。", QMessageBox.StandardButton.Ok
            )
            self._clean()
            return super().exec()
        else:
            return self.accept()

    def closeEvent(self, event):
        """处理窗口关闭事件"""
        if self.thread.isRunning():
            self.thread.stop()
            self.thread.wait()
        self.on_finished()
        event.accept()

    def update_progress(self, percent: int, elapsed_ms: int):
        """更新进度条和剩余时间"""
        self.progressBar.setValue(percent)

        if percent > 0:
            estimated_total_ms = int(elapsed_ms / (percent / 100))
            remaining_ms = max(0, estimated_total_ms - elapsed_ms)
            self.timeLabel.setText(f"预计剩余时间：{remaining_ms // 1000} 秒")
        else:
            self.timeLabel.setText("预计剩余时间：-- 秒")

    def on_finished(self):
        """清理完成时的处理"""
        if self._finished_handled:
            return
        self._finished_handled = True
        self._check_space()
        self.accept()
        QMessageBox().warning(self.parent(), "清理完成", f"清理已完成，当前磁盘可用空间：{self.free_space:.2f} GB", QMessageBox.StandardButton.Ok)


class CleanThread(QThread):
    """用于后台清理的线程"""

    progress = Signal(int, int)  # emit (percent, elapsed_ms)
    finished = Signal()

    def __init__(self, folder: str = SYS_SAVE_FOLDER, days: int = SYS_DAYS_OLD):
        super().__init__()
        self.folder = folder
        self.days = days
        self._stop_requested = False

    def run(self):
        delete_before = datetime.now() - timedelta(days=self.days)
        folders_to_delete = []

        # 查找符合条件的文件夹
        for root, dirs, _ in os.walk(self.folder):
            for d in dirs:
                full_path = os.path.join(root, d)
                try:
                    create_time = datetime.fromtimestamp(os.path.getctime(full_path))
                    if create_time < delete_before:
                        folders_to_delete.append(full_path)
                except Exception as e:
                    logger.error(f"读取创建时间失败: {full_path}", exc_info=e)

        total = len(folders_to_delete)
        timer = QElapsedTimer()
        timer.start()

        # 逐个删除文件夹
        for i, folder in enumerate(folders_to_delete):
            if self._stop_requested:
                break
            try:
                shutil.rmtree(folder)
            except Exception as e:
                logger.error(f"删除失败: {folder}", exc_info=e)

            # 计算并发送进度
            percent = int((i + 1) / total * 100) if total > 0 else 100
            elapsed_ms = timer.elapsed()
            self.progress.emit(percent, elapsed_ms)
            time.sleep(0.05)

        self.finished.emit()

    def stop(self):
        """停止清理过程"""
        self._stop_requested = True
