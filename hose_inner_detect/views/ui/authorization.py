# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'authorization.ui'
##
## Created by: Qt User Interface Compiler version 6.9.0
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import QCoreApplication, QDate, QDateTime, QLocale, QMetaObject, QObject, QPoint, QRect, QSize, QTime, QUrl, Qt
from PySide6.QtGui import (
    QBrush,
    QColor,
    QConicalGradient,
    QCursor,
    QFont,
    QFontDatabase,
    QGradient,
    QIcon,
    QImage,
    QKeySequence,
    QLinearGradient,
    QPainter,
    QPalette,
    QPixmap,
    QRadialGradient,
    QTransform,
)
from PySide6.QtWidgets import QApplication, QDialog, QGroupBox, QLabel, QLineEdit, QPushButton, QSizePolicy, QTextBrowser, QWidget


class Ui_AuthWindow(object):
    def setupUi(self, AuthWindow):
        if not AuthWindow.objectName():
            AuthWindow.setObjectName("AuthWindow")
        AuthWindow.resize(528, 285)
        self.label_6 = QLabel(AuthWindow)
        self.label_6.setObjectName("label_6")
        self.label_6.setGeometry(QRect(20, 10, 81, 16))
        self.btn_close = QPushButton(AuthWindow)
        self.btn_close.setObjectName("btn_close")
        self.btn_close.setGeometry(QRect(430, 250, 75, 23))
        self.btn_acticve = QPushButton(AuthWindow)
        self.btn_acticve.setObjectName("btn_acticve")
        self.btn_acticve.setGeometry(QRect(430, 10, 71, 23))
        self.groupBox = QGroupBox(AuthWindow)
        self.groupBox.setObjectName("groupBox")
        self.groupBox.setGeometry(QRect(20, 50, 481, 171))
        self.label = QLabel(self.groupBox)
        self.label.setObjectName("label")
        self.label.setGeometry(QRect(10, 30, 54, 12))
        self.text_device_code = QLabel(self.groupBox)
        self.text_device_code.setObjectName("text_device_code")
        self.text_device_code.setGeometry(QRect(90, 30, 311, 16))
        self.label_2 = QLabel(self.groupBox)
        self.label_2.setObjectName("label_2")
        self.label_2.setGeometry(QRect(10, 60, 54, 12))
        self.txt_code = QTextBrowser(self.groupBox)
        self.txt_code.setObjectName("txt_code")
        self.txt_code.setGeometry(QRect(90, 60, 381, 71))
        self.txt_code.setStyleSheet("background-color: rgb(255, 255, 255);\n" "border:4px;")
        self.label_3 = QLabel(self.groupBox)
        self.label_3.setObjectName("label_3")
        self.label_3.setGeometry(QRect(10, 150, 54, 12))
        self.lab_state = QLabel(self.groupBox)
        self.lab_state.setObjectName("lab_state")
        self.lab_state.setGeometry(QRect(90, 150, 54, 12))
        self.btn_copy = QPushButton(self.groupBox)
        self.btn_copy.setObjectName("btn_copy")
        self.btn_copy.setGeometry(QRect(420, 30, 50, 21))
        self.lineEdit = QLineEdit(AuthWindow)
        self.lineEdit.setObjectName("lineEdit")
        self.lineEdit.setGeometry(QRect(110, 10, 261, 20))
        self.lineEdit.setStyleSheet("background-color: rgb(255, 255, 255);\n" "border:4px;")
        self.btn_file = QPushButton(AuthWindow)
        self.btn_file.setObjectName("btn_file")
        self.btn_file.setGeometry(QRect(380, 10, 41, 23))

        self.retranslateUi(AuthWindow)

        QMetaObject.connectSlotsByName(AuthWindow)

    # setupUi

    def retranslateUi(self, AuthWindow):
        AuthWindow.setWindowTitle(QCoreApplication.translate("AuthWindow", "Dialog", None))
        self.label_6.setText(QCoreApplication.translate("AuthWindow", "\u6388\u6743\u6587\u4ef6", None))
        self.btn_close.setText(QCoreApplication.translate("AuthWindow", "\u5173  \u95ed", None))
        self.btn_acticve.setText(QCoreApplication.translate("AuthWindow", "\u6fc0\u6d3b", None))
        self.groupBox.setTitle(QCoreApplication.translate("AuthWindow", "\u6388\u6743\u4fe1\u606f", None))
        self.label.setText(QCoreApplication.translate("AuthWindow", "\u672c\u673a\u5730\u5740\uff1a", None))
        self.text_device_code.setText("")
        self.label_2.setText(QCoreApplication.translate("AuthWindow", "\u6388\u6743\u7801\uff1a", None))
        self.label_3.setText(QCoreApplication.translate("AuthWindow", "\u6fc0\u6d3b\u72b6\u6001\uff1a", None))
        self.lab_state.setText("")
        self.btn_copy.setText(QCoreApplication.translate("AuthWindow", "\u590d\u5236", None))
        self.btn_file.setText(QCoreApplication.translate("AuthWindow", "\u6d4f\u89c8", None))

    # retranslateUi
