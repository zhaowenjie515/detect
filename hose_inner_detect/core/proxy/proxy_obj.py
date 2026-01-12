from PySide6.QtCore import QObject, Property, Signal


class ProxyObj(QObject):
    valueChanged = Signal(object)

    def __init__(self, slot=None):
        super().__init__()
        self._value = ""
        if slot:
            self.valueChanged.connect(slot)

    @Property(object, notify=valueChanged)
    def data(self):
        return self._value

    @data.setter
    def data(self, new_value):
        try:
            if new_value != self._value:
                self._value = new_value
                self.valueChanged.emit(self._value)
        except (ValueError, TypeError):
            pass  # 保持原值不变

    def setValue(self, value):
        self.data = value

    def value(self):
        return self.data
