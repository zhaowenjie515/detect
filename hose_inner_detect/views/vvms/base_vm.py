from PySide6.QtCore import QObject, Signal


class BaseViewModel(QObject):
    dialog_msg = Signal(dict)  # 对话框消息
    ui_update = Signal(dict)  # 更新视图状态

    def emit_warn(self, msg):
        self.dialog_msg.emit({"type": "warning", "msg": msg})

    def emit_question(self, msg):
        self.dialog_msg.emit({"type": "question", "msg": msg})

    def emit_about(self, msg):
        self.dialog_msg.emit({"type": "about", "msg": msg})

    def emit_info(self, msg):
        self.dialog_msg.emit({"type": "information", "msg": msg})
