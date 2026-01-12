# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'password.ui'
##
## Created by: Qt User Interface Compiler version 6.9.0
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QDialog, QLabel, QLineEdit,
    QPushButton, QSizePolicy, QWidget)

class Ui_PWDWindow(object):
    def setupUi(self, PWDWindow):
        if not PWDWindow.objectName():
            PWDWindow.setObjectName(u"PWDWindow")
        PWDWindow.resize(400, 200)
        PWDWindow.setMinimumSize(QSize(400, 200))
        PWDWindow.setMaximumSize(QSize(400, 200))
        self.label = QLabel(PWDWindow)
        self.label.setObjectName(u"label")
        self.label.setGeometry(QRect(20, 20, 71, 16))
        self.btn_confirm = QPushButton(PWDWindow)
        self.btn_confirm.setObjectName(u"btn_confirm")
        self.btn_confirm.setGeometry(QRect(130, 120, 131, 51))
        font = QFont()
        font.setPointSize(14)
        font.setBold(True)
        self.btn_confirm.setFont(font)
        self.btn_confirm.setStyleSheet(u"")
        self.lineEdit = QLineEdit(PWDWindow)
        self.lineEdit.setObjectName(u"lineEdit")
        self.lineEdit.setGeometry(QRect(20, 50, 351, 41))
        font1 = QFont()
        font1.setPointSize(16)
        self.lineEdit.setFont(font1)
        self.lineEdit.setStyleSheet(u"background-color: rgb(255, 255, 255);\n"
"        border:none;")
        self.lineEdit.setInputMethodHints(Qt.InputMethodHint.ImhNone)

        self.retranslateUi(PWDWindow)

        QMetaObject.connectSlotsByName(PWDWindow)
    # setupUi

    def retranslateUi(self, PWDWindow):
        PWDWindow.setWindowTitle(QCoreApplication.translate("PWDWindow", u"Dialog", None))
        self.label.setText(QCoreApplication.translate("PWDWindow", u"\u8f93\u5165\u5bc6\u7801\uff1a", None))
        self.btn_confirm.setText(QCoreApplication.translate("PWDWindow", u"\u786e  \u5b9a", None))
        self.lineEdit.setInputMask("")
        self.lineEdit.setText("")
    # retranslateUi

