# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'settings.ui'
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
from PySide6.QtWidgets import (QApplication, QGridLayout, QGroupBox, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QSizePolicy,
    QSpacerItem, QSpinBox, QWidget)

from views.widgets.switch_button import SwitchButton

class Ui_Settings(object):
    def setupUi(self, Settings):
        if not Settings.objectName():
            Settings.setObjectName(u"Settings")
        Settings.resize(760, 635)
        Settings.setMinimumSize(QSize(0, 0))
        Settings.setMaximumSize(QSize(16777215, 16777215))
        self.groupBox = QGroupBox(Settings)
        self.groupBox.setObjectName(u"groupBox")
        self.groupBox.setGeometry(QRect(20, 10, 721, 331))
        font = QFont()
        font.setPointSize(16)
        self.groupBox.setFont(font)
        self.gridLayoutWidget = QWidget(self.groupBox)
        self.gridLayoutWidget.setObjectName(u"gridLayoutWidget")
        self.gridLayoutWidget.setGeometry(QRect(20, 40, 681, 271))
        self.gridLayout_2 = QGridLayout(self.gridLayoutWidget)
        self.gridLayout_2.setSpacing(8)
        self.gridLayout_2.setObjectName(u"gridLayout_2")
        self.gridLayout_2.setContentsMargins(0, 0, 0, 0)
        self.chk_save = SwitchButton(self.gridLayoutWidget)
        self.chk_save.setObjectName(u"chk_save")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.chk_save.sizePolicy().hasHeightForWidth())
        self.chk_save.setSizePolicy(sizePolicy)
        self.chk_save.setMinimumSize(QSize(70, 35))
        self.chk_save.setMaximumSize(QSize(70, 35))
        font1 = QFont()
        font1.setPointSize(15)
        self.chk_save.setFont(font1)

        self.gridLayout_2.addWidget(self.chk_save, 3, 1, 1, 1)

        self.label_17 = QLabel(self.gridLayoutWidget)
        self.label_17.setObjectName(u"label_17")
        font2 = QFont()
        font2.setFamilies([u"\u5b8b\u4f53"])
        font2.setPointSize(16)
        self.label_17.setFont(font2)
        self.label_17.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_2.addWidget(self.label_17, 2, 0, 1, 1)

        self.edt_cam_2 = QLineEdit(self.gridLayoutWidget)
        self.edt_cam_2.setObjectName(u"edt_cam_2")
        sizePolicy.setHeightForWidth(self.edt_cam_2.sizePolicy().hasHeightForWidth())
        self.edt_cam_2.setSizePolicy(sizePolicy)
        self.edt_cam_2.setMinimumSize(QSize(200, 44))
        self.edt_cam_2.setFont(font1)
        self.edt_cam_2.setInputMethodHints(Qt.InputMethodHint.ImhDigitsOnly)

        self.gridLayout_2.addWidget(self.edt_cam_2, 2, 3, 1, 1)

        self.edt_tcp_ip = QLineEdit(self.gridLayoutWidget)
        self.edt_tcp_ip.setObjectName(u"edt_tcp_ip")
        sizePolicy.setHeightForWidth(self.edt_tcp_ip.sizePolicy().hasHeightForWidth())
        self.edt_tcp_ip.setSizePolicy(sizePolicy)
        self.edt_tcp_ip.setMinimumSize(QSize(200, 44))
        self.edt_tcp_ip.setFont(font1)
        self.edt_tcp_ip.setInputMethodHints(Qt.InputMethodHint.ImhDigitsOnly)

        self.gridLayout_2.addWidget(self.edt_tcp_ip, 0, 1, 1, 1)

        self.chk_full = SwitchButton(self.gridLayoutWidget)
        self.chk_full.setObjectName(u"chk_full")
        sizePolicy.setHeightForWidth(self.chk_full.sizePolicy().hasHeightForWidth())
        self.chk_full.setSizePolicy(sizePolicy)
        self.chk_full.setMinimumSize(QSize(70, 35))
        self.chk_full.setMaximumSize(QSize(70, 35))
        self.chk_full.setFont(font1)

        self.gridLayout_2.addWidget(self.chk_full, 3, 3, 1, 1)

        self.label_13 = QLabel(self.gridLayoutWidget)
        self.label_13.setObjectName(u"label_13")
        self.label_13.setFont(font2)
        self.label_13.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_2.addWidget(self.label_13, 3, 2, 1, 1)

        self.label_12 = QLabel(self.gridLayoutWidget)
        self.label_12.setObjectName(u"label_12")
        self.label_12.setFont(font2)
        self.label_12.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_2.addWidget(self.label_12, 3, 0, 1, 1)

        self.edt_tcp_port = QLineEdit(self.gridLayoutWidget)
        self.edt_tcp_port.setObjectName(u"edt_tcp_port")
        sizePolicy.setHeightForWidth(self.edt_tcp_port.sizePolicy().hasHeightForWidth())
        self.edt_tcp_port.setSizePolicy(sizePolicy)
        self.edt_tcp_port.setMinimumSize(QSize(200, 44))
        self.edt_tcp_port.setFont(font1)
        self.edt_tcp_port.setInputMethodHints(Qt.InputMethodHint.ImhDigitsOnly)

        self.gridLayout_2.addWidget(self.edt_tcp_port, 0, 3, 1, 1)

        self.label_10 = QLabel(self.gridLayoutWidget)
        self.label_10.setObjectName(u"label_10")
        self.label_10.setFont(font2)
        self.label_10.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_2.addWidget(self.label_10, 1, 0, 1, 1)

        self.edt_cam_1 = QLineEdit(self.gridLayoutWidget)
        self.edt_cam_1.setObjectName(u"edt_cam_1")
        sizePolicy.setHeightForWidth(self.edt_cam_1.sizePolicy().hasHeightForWidth())
        self.edt_cam_1.setSizePolicy(sizePolicy)
        self.edt_cam_1.setMinimumSize(QSize(200, 44))
        self.edt_cam_1.setFont(font1)
        self.edt_cam_1.setInputMethodHints(Qt.InputMethodHint.ImhDigitsOnly)

        self.gridLayout_2.addWidget(self.edt_cam_1, 1, 3, 1, 1)

        self.label_11 = QLabel(self.gridLayoutWidget)
        self.label_11.setObjectName(u"label_11")
        self.label_11.setFont(font2)
        self.label_11.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_2.addWidget(self.label_11, 0, 2, 1, 1)

        self.label_16 = QLabel(self.gridLayoutWidget)
        self.label_16.setObjectName(u"label_16")
        self.label_16.setFont(font2)
        self.label_16.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_2.addWidget(self.label_16, 1, 2, 1, 1)

        self.label_9 = QLabel(self.gridLayoutWidget)
        self.label_9.setObjectName(u"label_9")
        self.label_9.setFont(font2)
        self.label_9.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_2.addWidget(self.label_9, 0, 0, 1, 1)

        self.edt_local_1 = QLineEdit(self.gridLayoutWidget)
        self.edt_local_1.setObjectName(u"edt_local_1")
        sizePolicy.setHeightForWidth(self.edt_local_1.sizePolicy().hasHeightForWidth())
        self.edt_local_1.setSizePolicy(sizePolicy)
        self.edt_local_1.setMinimumSize(QSize(200, 44))
        self.edt_local_1.setFont(font1)
        self.edt_local_1.setInputMethodHints(Qt.InputMethodHint.ImhDigitsOnly)

        self.gridLayout_2.addWidget(self.edt_local_1, 1, 1, 1, 1)

        self.label_18 = QLabel(self.gridLayoutWidget)
        self.label_18.setObjectName(u"label_18")
        self.label_18.setFont(font2)
        self.label_18.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_2.addWidget(self.label_18, 2, 2, 1, 1)

        self.edt_local_2 = QLineEdit(self.gridLayoutWidget)
        self.edt_local_2.setObjectName(u"edt_local_2")
        sizePolicy.setHeightForWidth(self.edt_local_2.sizePolicy().hasHeightForWidth())
        self.edt_local_2.setSizePolicy(sizePolicy)
        self.edt_local_2.setMinimumSize(QSize(200, 44))
        self.edt_local_2.setFont(font1)
        self.edt_local_2.setInputMethodHints(Qt.InputMethodHint.ImhDigitsOnly)

        self.gridLayout_2.addWidget(self.edt_local_2, 2, 1, 1, 1)

        self.groupBox_2 = QGroupBox(Settings)
        self.groupBox_2.setObjectName(u"groupBox_2")
        self.groupBox_2.setGeometry(QRect(20, 350, 721, 271))
        sizePolicy1 = QSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Maximum)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.groupBox_2.sizePolicy().hasHeightForWidth())
        self.groupBox_2.setSizePolicy(sizePolicy1)
        self.groupBox_2.setFont(font)
        self.gridLayoutWidget_3 = QWidget(self.groupBox_2)
        self.gridLayoutWidget_3.setObjectName(u"gridLayoutWidget_3")
        self.gridLayoutWidget_3.setGeometry(QRect(20, 40, 681, 211))
        self.gridLayout = QGridLayout(self.gridLayoutWidget_3)
        self.gridLayout.setSpacing(8)
        self.gridLayout.setObjectName(u"gridLayout")
        self.gridLayout.setContentsMargins(0, 0, 0, 0)
        self.label_24 = QLabel(self.gridLayoutWidget_3)
        self.label_24.setObjectName(u"label_24")
        sizePolicy2 = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Preferred)
        sizePolicy2.setHorizontalStretch(0)
        sizePolicy2.setVerticalStretch(0)
        sizePolicy2.setHeightForWidth(self.label_24.sizePolicy().hasHeightForWidth())
        self.label_24.setSizePolicy(sizePolicy2)
        self.label_24.setFont(font2)
        self.label_24.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout.addWidget(self.label_24, 1, 0, 1, 1)

        self.spb_sort_num = QSpinBox(self.gridLayoutWidget_3)
        self.spb_sort_num.setObjectName(u"spb_sort_num")
        sizePolicy.setHeightForWidth(self.spb_sort_num.sizePolicy().hasHeightForWidth())
        self.spb_sort_num.setSizePolicy(sizePolicy)
        self.spb_sort_num.setMinimumSize(QSize(150, 44))
        self.spb_sort_num.setFont(font1)
        self.spb_sort_num.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)
        self.spb_sort_num.setMaximum(999)
        self.spb_sort_num.setValue(2)

        self.gridLayout.addWidget(self.spb_sort_num, 0, 1, 1, 1)

        self.label_22 = QLabel(self.gridLayoutWidget_3)
        self.label_22.setObjectName(u"label_22")
        sizePolicy2.setHeightForWidth(self.label_22.sizePolicy().hasHeightForWidth())
        self.label_22.setSizePolicy(sizePolicy2)
        self.label_22.setMinimumSize(QSize(72, 30))
        self.label_22.setFont(font2)
        self.label_22.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.gridLayout.addWidget(self.label_22, 0, 2, 1, 1)

        self.label_23 = QLabel(self.gridLayoutWidget_3)
        self.label_23.setObjectName(u"label_23")
        sizePolicy2.setHeightForWidth(self.label_23.sizePolicy().hasHeightForWidth())
        self.label_23.setSizePolicy(sizePolicy2)
        self.label_23.setFont(font2)
        self.label_23.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout.addWidget(self.label_23, 0, 0, 1, 1)

        self.spb_sort_delay = QSpinBox(self.gridLayoutWidget_3)
        self.spb_sort_delay.setObjectName(u"spb_sort_delay")
        sizePolicy.setHeightForWidth(self.spb_sort_delay.sizePolicy().hasHeightForWidth())
        self.spb_sort_delay.setSizePolicy(sizePolicy)
        self.spb_sort_delay.setMinimumSize(QSize(150, 44))
        self.spb_sort_delay.setFont(font1)
        self.spb_sort_delay.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)
        self.spb_sort_delay.setMaximum(9999)
        self.spb_sort_delay.setValue(0)

        self.gridLayout.addWidget(self.spb_sort_delay, 0, 3, 1, 1)

        self.label_25 = QLabel(self.gridLayoutWidget_3)
        self.label_25.setObjectName(u"label_25")
        sizePolicy2.setHeightForWidth(self.label_25.sizePolicy().hasHeightForWidth())
        self.label_25.setSizePolicy(sizePolicy2)
        self.label_25.setFont(font2)
        self.label_25.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout.addWidget(self.label_25, 2, 0, 1, 1)

        self.spb_grab_delay = QSpinBox(self.gridLayoutWidget_3)
        self.spb_grab_delay.setObjectName(u"spb_grab_delay")
        sizePolicy3 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        sizePolicy3.setHorizontalStretch(0)
        sizePolicy3.setVerticalStretch(0)
        sizePolicy3.setHeightForWidth(self.spb_grab_delay.sizePolicy().hasHeightForWidth())
        self.spb_grab_delay.setSizePolicy(sizePolicy3)
        self.spb_grab_delay.setMinimumSize(QSize(0, 44))
        self.spb_grab_delay.setFont(font1)
        self.spb_grab_delay.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)
        self.spb_grab_delay.setMaximum(9999)
        self.spb_grab_delay.setValue(0)

        self.gridLayout.addWidget(self.spb_grab_delay, 1, 1, 1, 1)

        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout.addItem(self.horizontalSpacer)

        self.btn_active = QPushButton(self.gridLayoutWidget_3)
        self.btn_active.setObjectName(u"btn_active")
        sizePolicy.setHeightForWidth(self.btn_active.sizePolicy().hasHeightForWidth())
        self.btn_active.setSizePolicy(sizePolicy)
        self.btn_active.setMinimumSize(QSize(60, 30))
        font3 = QFont()
        font3.setFamilies([u"\u5b8b\u4f53"])
        font3.setPointSize(10)
        self.btn_active.setFont(font3)
        icon = QIcon()
        icon.addFile(u":/icons/resources/pic/warning.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.btn_active.setIcon(icon)
        self.btn_active.setFlat(True)

        self.horizontalLayout.addWidget(self.btn_active)

        self.horizontalSpacer_2 = QSpacerItem(20, 20, QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Minimum)

        self.horizontalLayout.addItem(self.horizontalSpacer_2)


        self.gridLayout.addLayout(self.horizontalLayout, 2, 3, 1, 1)

        self.spb_warn_max = QSpinBox(self.gridLayoutWidget_3)
        self.spb_warn_max.setObjectName(u"spb_warn_max")
        sizePolicy3.setHeightForWidth(self.spb_warn_max.sizePolicy().hasHeightForWidth())
        self.spb_warn_max.setSizePolicy(sizePolicy3)
        self.spb_warn_max.setMinimumSize(QSize(0, 44))
        self.spb_warn_max.setFont(font1)
        self.spb_warn_max.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)
        self.spb_warn_max.setMaximum(999)
        self.spb_warn_max.setValue(10)

        self.gridLayout.addWidget(self.spb_warn_max, 2, 1, 1, 1)


        self.retranslateUi(Settings)

        QMetaObject.connectSlotsByName(Settings)
    # setupUi

    def retranslateUi(self, Settings):
        Settings.setWindowTitle(QCoreApplication.translate("Settings", u"Form", None))
        self.groupBox.setTitle(QCoreApplication.translate("Settings", u"\u57fa\u7840\u914d\u7f6e", None))
        self.chk_save.setText("")
        self.label_17.setText(QCoreApplication.translate("Settings", u"2#\u7f51\u53e3\u5730\u5740:", None))
        self.edt_tcp_ip.setInputMask("")
        self.chk_full.setText("")
        self.label_13.setText(QCoreApplication.translate("Settings", u"\u5168   \u5c4f:", None))
        self.label_12.setText(QCoreApplication.translate("Settings", u"\u4fdd\u5b58\u56fe\u7247:", None))
        self.label_10.setText(QCoreApplication.translate("Settings", u"1#\u7f51\u53e3\u5730\u5740:", None))
        self.label_11.setText(QCoreApplication.translate("Settings", u"PLC\u7aef\u53e3:", None))
        self.label_16.setText(QCoreApplication.translate("Settings", u"1#\u76f8\u673a\u5730\u5740:", None))
        self.label_9.setText(QCoreApplication.translate("Settings", u"PLC\u5730\u5740:", None))
        self.edt_local_1.setInputMask("")
        self.label_18.setText(QCoreApplication.translate("Settings", u"2#\u76f8\u673a\u5730\u5740:", None))
        self.edt_local_2.setInputMask("")
        self.groupBox_2.setTitle(QCoreApplication.translate("Settings", u"\u7cfb\u7edf\u914d\u7f6e", None))
        self.label_24.setText(QCoreApplication.translate("Settings", u"\u53d6\u56fe\u5ef6\u8fdf(ms):", None))
        self.label_22.setText(QCoreApplication.translate("Settings", u"\u5206\u62e3\u5ef6\u8fdf(ms):", None))
        self.label_23.setText(QCoreApplication.translate("Settings", u"\u5206\u62e3\u5de5\u4f4d:", None))
        self.label_25.setText(QCoreApplication.translate("Settings", u"\u8fde\u7eed\u544a\u8b66\u6570:", None))
        self.btn_active.setText(QCoreApplication.translate("Settings", u"\u6fc0 \u6d3b", None))
    # retranslateUi

