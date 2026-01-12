from PySide6.QtWidgets import QMessageBox
from core.services.auth_service import AuthService
from views.ui.settings import Ui_Settings
from views.vvms.active_v import ActiveWindow
from views.vvms.settings_vm import SettingsViewModel
from views.widgets.component import SampleDialog


class SettingsWindow(SampleDialog, Ui_Settings):
    """
    系统设置窗口
    """

    def __init__(self, *args, **kwargs):
        super(SettingsWindow, self).__init__("系统设置窗口", *args, **kwargs)
        self.vm: SettingsViewModel = SettingsViewModel()

        self._init_ui()
        self._setup_bindings()

    def _init_ui(self):
        self.chk_full.SetDrawType(1)
        self.chk_save.SetDrawType(1)

        self.btn_active.setVisible(not AuthService.check_permanent())

        # 是否激活
        self.btn_active.clicked.connect(lambda: self._active())

    def _setup_bindings(self):
        # 绑定ViewModel信号到UI更新
        self.vm.tcp_ip.valueChanged.connect(self.edt_tcp_ip.setText)
        self.edt_tcp_ip.textChanged.connect(self.vm.tcp_ip.setValue)

        self.vm.tcp_port.valueChanged.connect(lambda v: self.edt_tcp_port.setText(str(v)))
        self.edt_tcp_port.textChanged.connect(self.vm.tcp_port.setValue)

        self.vm.localhost1.valueChanged.connect(lambda v: self.edt_local_1.setText(str(v)))
        self.edt_local_1.textChanged.connect(self.vm.localhost1.setValue)

        self.vm.localhost2.valueChanged.connect(lambda v: self.edt_local_2.setText(str(v)))
        self.edt_local_2.textChanged.connect(self.vm.localhost2.setValue)

        self.vm.camera_host1.valueChanged.connect(lambda v: self.edt_cam_1.setText(str(v)))
        self.edt_cam_1.textChanged.connect(self.vm.camera_host1.setValue)

        self.vm.camera_host2.valueChanged.connect(lambda v: self.edt_cam_2.setText(str(v)))
        self.edt_cam_2.textChanged.connect(self.vm.camera_host2.setValue)

        self.vm.full_show.valueChanged.connect(self.chk_full.setChecked)
        self.chk_full.stateChanged.connect(self.vm.full_show.setValue)

        self.vm.save_ok.valueChanged.connect(self.chk_save.setChecked)
        self.chk_save.stateChanged.connect(self.vm.save_ok.setValue)

        self.vm.sort_num.valueChanged.connect(self.spb_sort_num.setValue)
        self.spb_sort_num.valueChanged.connect(self.vm.sort_num.setValue)

        self.vm.sort_delay.valueChanged.connect(self.spb_sort_delay.setValue)
        self.spb_sort_delay.valueChanged.connect(self.vm.sort_delay.setValue)

        self.vm.grab_delay.valueChanged.connect(self.spb_grab_delay.setValue)
        self.spb_grab_delay.valueChanged.connect(self.vm.grab_delay.setValue)

        self.vm.warn_max.valueChanged.connect(self.spb_warn_max.setValue)
        self.spb_warn_max.valueChanged.connect(self.vm.warn_max.setValue)

        # 加载数据
        self.vm.load_config_info()

    # 永久激活码
    def _active(self):
        ac = ActiveWindow(parent=self)
        ac.exec()
        if ac.pemanent:
            self.btn_active.setVisible(False)

    def closeEvent(self, event):  # 函数名固定不可变
        reply = QMessageBox.question(self, "确认", "退出系统设置窗口，将直接保存数据！", QMessageBox.StandardButton.Ok, QMessageBox.StandardButton.Cancel)
        if reply == QMessageBox.StandardButton.Ok:
            self.vm.save()
        event.accept()  # 关闭窗口
