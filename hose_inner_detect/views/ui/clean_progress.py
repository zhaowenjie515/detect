# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'clean_progress.ui'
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
from PySide6.QtWidgets import (QApplication, QDialog, QLabel, QProgressBar,
    QSizePolicy, QVBoxLayout, QWidget)

class Ui_CleanProgressWindow(object):
    def setupUi(self, CleanProgressWindow):
        if not CleanProgressWindow.objectName():
            CleanProgressWindow.setObjectName(u"CleanProgressWindow")
        CleanProgressWindow.resize(415, 153)
        self.verticalLayoutWidget = QWidget(CleanProgressWindow)
        self.verticalLayoutWidget.setObjectName(u"verticalLayoutWidget")
        self.verticalLayoutWidget.setGeometry(QRect(10, 20, 382, 101))
        self.verticalLayout_2 = QVBoxLayout(self.verticalLayoutWidget)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.verticalLayout_2.setContentsMargins(0, 0, 0, 0)
        self.label = QLabel(self.verticalLayoutWidget)
        self.label.setObjectName(u"label")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.label.sizePolicy().hasHeightForWidth())
        self.label.setSizePolicy(sizePolicy)

        self.verticalLayout_2.addWidget(self.label)

        self.progressBar = QProgressBar(self.verticalLayoutWidget)
        self.progressBar.setObjectName(u"progressBar")
        sizePolicy.setHeightForWidth(self.progressBar.sizePolicy().hasHeightForWidth())
        self.progressBar.setSizePolicy(sizePolicy)
        self.progressBar.setMinimumSize(QSize(0, 5))
        self.progressBar.setMaximum(100)
        self.progressBar.setTextVisible(True)

        self.verticalLayout_2.addWidget(self.progressBar)

        self.timeLabel = QLabel(self.verticalLayoutWidget)
        self.timeLabel.setObjectName(u"timeLabel")
        sizePolicy.setHeightForWidth(self.timeLabel.sizePolicy().hasHeightForWidth())
        self.timeLabel.setSizePolicy(sizePolicy)

        self.verticalLayout_2.addWidget(self.timeLabel)


        self.retranslateUi(CleanProgressWindow)

        QMetaObject.connectSlotsByName(CleanProgressWindow)
    # setupUi

    def retranslateUi(self, CleanProgressWindow):
        CleanProgressWindow.setWindowTitle(QCoreApplication.translate("CleanProgressWindow", u"Dialog", None))
        self.label.setText(QCoreApplication.translate("CleanProgressWindow", u"\u6b63\u5728\u5220\u9664\u6587\u4ef6\u5939...", None))
        self.timeLabel.setText(QCoreApplication.translate("CleanProgressWindow", u"\u9884\u8ba1\u5269\u4f59\u65f6\u95f4\uff1a-- \u79d2", None))
    # retranslateUi

