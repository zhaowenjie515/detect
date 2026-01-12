from PySide6.QtWidgets import QApplication


from views.vvms.auth_v import AuthWindow


if __name__ == "__main__":
    app = QApplication([])

    a = AuthWindow()
    a.exec()

    print("auth done")

    app.exec()
