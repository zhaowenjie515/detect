from PySide6.QtWidgets import QApplication

from constants.constant import EVENT_SWITCH_PRODUCT
from utils.event_bus import EventBus


def print_event(data):
    print(data)


def print_event1():
    # print(a)
    print("adasda")


if __name__ == "__main__":
    app = QApplication([])

    EventBus().subscribe(b"\0x1", print_event)
    EventBus().subscribe(b"\0x2", print_event1)

    EventBus().publish(b"\0x1", "test")
    EventBus().publish(b"\0x2")
    print("publish")
    app.exec()
