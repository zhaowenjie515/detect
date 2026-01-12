import os
from pathlib import Path

from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox
from loguru import logger

from config.config import SYS_AUTH_FOLDER
from core.services.auth_service import AUTH_STATE, AuthService
from views.ui.authorization import Ui_AuthWindow
from views.widgets.component import SampleDialog


class AuthWindow(SampleDialog, Ui_AuthWindow):
    """
    授权窗口
    """

    def __init__(self):
        super().__init__()

        self.is_active = False
        self.active_msg = "未激活"

        self._init()

        # 读取许可证
        self.read_license()
        self.set_license_ui_state()

    def exec(self) -> int:
        """
        重写exec方法
        如果已经激活，直接返回Accepted不显示窗口
        """
        if self.is_active:
            return self.accept()
        return super().exec()

    def _init(self):
        self.uuid = AuthService.get_mac_address()
        self.text_device_code.setText(self.uuid)
        self.text_device_code.adjustSize()
        self.lab_state.setText("未激活")
        self.lineEdit.setPlaceholderText("请选择许可证文件")
        self.txt_code.setPlaceholderText("请选择许可证文件")
        self.txt_code.setEnabled(False)

        self.btn_close.clicked.connect(self.close)
        self.btn_file.clicked.connect(lambda: self.chose_license(True))
        self.btn_acticve.clicked.connect(lambda: self.chose_license(False))
        self.btn_copy.clicked.connect(self.copy_device_code)

    def read_license(self, license_path=None):
        """读取并验证许可证文件"""
        try:
            if not license_path:
                license_path = Path(SYS_AUTH_FOLDER)
                license_path.mkdir(exist_ok=True)
            if license_path.is_file():
                license_file = license_path
            else:
                license_files = list(Path(SYS_AUTH_FOLDER).glob("*.lic"))
                if len(license_files) == 0:
                    self.is_active = False
                    self.active_msg = "未发现许可证文件"
                    return

                # 2. 读取文件内容
                license_file = license_files[0]
            self.lineEdit.setText(str(license_file))

            with open(license_file, "r", encoding="utf-8") as f:
                lic_msg = f.read().strip()  # 读取并去除空白字符

            if not lic_msg:
                self.is_active = False
                return

            aus, aut = AuthService.auth(lic_msg)

            if aus == AUTH_STATE.AUTH_FAIL:
                self.is_active = False
                self.active_msg = "激活失败，无效的许可证。"
                return

            if aus == AUTH_STATE.AUTH_PERMANENT:
                self.is_active = True
                self.active_msg = "已永久激活"
                return

            if aus == AUTH_STATE.AUTH_SUCCESS:
                self.is_active = True
                self.active_msg = f"已激活，授权时间截止 {aut}。"
                return

            self.active_msg = f"激活码已过期，授权时间截止 {aut}。"
        except Exception as e:
            logger.error("读取许可证失败")
            QMessageBox().warning(self, "许可证错误", str(e))
        self.is_active = False

    def chose_license(self, file: bool = True):
        """获取并验证许可证文件"""
        try:
            if file:
                # 1. 获取许可证文件路径
                license_file_path, _ = QFileDialog.getOpenFileName(self, "选择许可证文件", os.path.expanduser("~"), "许可证文件 (*.lic);;")

                if not license_file_path:  # 用户取消选择
                    return
                license_file_path = Path(license_file_path.strip())
            else:
                license_file_path = Path(self.lineEdit.text().strip())

            # 1. 检查文件是否存在
            if not Path(license_file_path).is_file():
                QMessageBox().warning(self, "错误", "许可证文件不存在")
                return

            with open(license_file_path, "r", encoding="utf-8") as f:
                license_content = f.readline().strip()  # 读取并去除首尾空白

                if not license_content:  # 空文件检查
                    QMessageBox().warning(self, "错误", "许可证文件为空")
                    return

            # 5. 验证并加载许可证
            self.read_license(license_file_path)
            self.set_license_ui_state()

            if self.is_active:
                # 2. 读取许可证内容
                license_dir = Path(SYS_AUTH_FOLDER)
                license_dir.mkdir(exist_ok=True)  # 确保目录存在

                # 3. 清理旧许可证文件
                for old_file in license_dir.glob("*.lic"):
                    try:
                        old_file.unlink()
                    except Exception as e:
                        QMessageBox().warning(self, "警告", f"无法删除旧许可证: {str(e)}")
                        continue

                # 4. 保存新许可证
                new_license_path = license_dir / Path(license_file_path).name
                try:
                    with open(new_license_path, "w", encoding="utf-8") as f:
                        f.write(license_content)
                except IOError as e:
                    self.is_active = False
                    self.active_msg = "无法保存许可证"
                    QMessageBox().critical(self, "错误", f"无法保存许可证: {str(e)}")
        except Exception as e:
            QMessageBox.critical(self, "严重错误", f"处理许可证时发生意外错误:\n{str(e)}")

    def set_license_ui_state(self):
        """设置许可证相关的UI状态"""
        self.lineEdit.setEnabled(not self.is_active)
        self.btn_acticve.setEnabled(not self.is_active)
        self.lab_state.setText(self.active_msg)
        # 设置文字颜色
        if self.is_active:
            self.lab_state.setStyleSheet("color: green;")
        else:
            self.lab_state.setStyleSheet("color: red;")
        self.lab_state.adjustSize()
        logger.info(self.active_msg)

    def copy_device_code(self):
        clipboard = QApplication.clipboard()
        clipboard.setText(self.uuid)
        QMessageBox.information(self, "提示", "已复制")
