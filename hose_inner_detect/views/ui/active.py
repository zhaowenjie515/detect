# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'active.ui'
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

class Ui_ActiveWindow(object):
    def setupUi(self, ActiveWindow):
        if not ActiveWindow.objectName():
            ActiveWindow.setObjectName(u"ActiveWindow")
        ActiveWindow.resize(400, 200)
        ActiveWindow.setMinimumSize(QSize(400, 200))
        ActiveWindow.setMaximumSize(QSize(400, 200))
        self.label = QLabel(ActiveWindow)
        self.label.setObjectName(u"label")
        self.label.setGeometry(QRect(20, 20, 71, 16))
        self.lineEdit = QLineEdit(ActiveWindow)
        self.lineEdit.setObjectName(u"lineEdit")
        self.lineEdit.setGeometry(QRect(20, 50, 351, 41))
        font = QFont()
        font.setPointSize(16)
        self.lineEdit.setFont(font)
        self.lineEdit.setStyleSheet(u"background-color: rgb(255, 255, 255);\n"
"        border:none;")
        self.lineEdit.setInputMethodHints(Qt.InputMethodHint.ImhNone)
        self.btn_confirm = QPushButton(ActiveWindow)
        self.btn_confirm.setObjectName(u"btn_confirm")
        self.btn_confirm.setGeometry(QRect(130, 120, 131, 51))
        font1 = QFont()
        font1.setPointSize(14)
        font1.setBold(True)
        self.btn_confirm.setFont(font1)

        self.retranslateUi(ActiveWindow)

        QMetaObject.connectSlotsByName(ActiveWindow)
    # setupUi

    def retranslateUi(self, ActiveWindow):
        ActiveWindow.setWindowTitle(QCoreApplication.translate("ActiveWindow", u"Dialog", None))
        self.label.setText(QCoreApplication.translate("ActiveWindow", u"\u6c38\u4e45\u6388\u6743\u7801\uff1a", None))
        self.lineEdit.setInputMask("")
        self.lineEdit.setText("")
        self.btn_confirm.setText(QCoreApplication.translate("ActiveWindow", u"\u786e  \u5b9a", None))
    # retranslateUi

