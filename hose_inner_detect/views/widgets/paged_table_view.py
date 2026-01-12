from typing import Any, List
from PySide6.QtCore import QRect, QSize, Qt, Signal
from PySide6.QtGui import QIntValidator, QPixmap
from PySide6.QtWidgets import QHeaderView, QStyle, QTableView, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QComboBox, QLineEdit, QSpinBox, QStyledItemDelegate

from views.widgets.component import ThumbnailDelegate
from views.widgets.paged_table_model import PagedTableModel


class ImageButtonDelegate(QStyledItemDelegate):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._button_rects = {}

    def paint(self, painter, option, index):
        # 必须先调用父类方法进行基础绘制
        super().paint(painter, option, index)

        # 获取数据
        data = index.data(Qt.UserRole)
        if not data:
            return

        # 绘制图片（假设数据中包含image_path）
        if "image_path" in data:
            pixmap = QPixmap(data["image_path"])
            if not pixmap.isNull():
                pixmap = pixmap.scaled(40, 40, Qt.KeepAspectRatio)
                rect = QRect(option.rect.x() + 5, option.rect.y() + (option.rect.height() - 40) // 2, 40, 40)
                painter.drawPixmap(rect, pixmap)

        # 绘制按钮
        if "buttons" in data:
            btn_width = 60
            btn_height = 25
            x = option.rect.right() - 10 - btn_width
            y = option.rect.y() + (option.rect.height() - btn_height) // 2

            for btn_text in data["buttons"]:
                btn_rect = QRect(x, y, btn_width, btn_height)
                self._button_rects[(index.row(), index.column(), btn_text)] = btn_rect

                # 绘制按钮
                painter.save()
                if option.state & QStyle.State_Selected:
                    painter.setBrush(Qt.lightGray)
                else:
                    painter.setBrush(Qt.white)
                painter.drawRect(btn_rect)
                painter.drawText(btn_rect, Qt.AlignCenter, btn_text)
                painter.restore()

                x -= btn_width + 5

    def sizeHint(self, option, index):
        return QSize(100, 50)  # 固定行高

    def editorEvent(self, event, model, option, index):
        if event.type() == event.MouseButtonPress:
            # 检查按钮点击
            data = index.data(Qt.UserRole)
            if data and "buttons" in data:
                for btn_text in data["buttons"]:
                    key = (index.row(), index.column(), btn_text)
                    if key in self._button_rects and self._button_rects[key].contains(event.pos()):
                        data["buttons"][btn_text]()  # 调用按钮回调
                        return True
        return super().editorEvent(event, model, option, index)


class PagedTableView(QWidget):
    """完整的分页表格组件"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._model = PagedTableModel()
        self._setup_ui()
        self._connect_signals()

    def _setup_ui(self):
        # 主布局
        layout = QVBoxLayout()

        # 表格视图
        self.table_view = QTableView()
        self.delegate = ThumbnailDelegate()
        self.table_view.setItemDelegate(self.delegate)
        self.table_view.setSelectionBehavior(QTableView.SelectRows)
        # self.table_view.setModel(self._model)
        self.table_view.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_view.setSelectionBehavior(QTableView.SelectRows)

        # 分页控制栏
        pagination_layout = QHBoxLayout()

        # 每页行数选择
        self.page_size_combo = QComboBox()
        self.page_size_combo.addItems(["10", "20", "50", "100"])
        self.page_size_combo.setCurrentText("20")

        # 导航按钮
        self.first_btn = QPushButton("首页")
        self.prev_btn = QPushButton("上一页")
        self.next_btn = QPushButton("下一页")
        self.last_btn = QPushButton("末页")

        # 页码显示和跳转
        self.page_label = QLabel()
        self.page_edit = QLineEdit()
        self.page_edit.setValidator(QIntValidator(1, 9999))
        self.page_edit.setFixedWidth(50)
        self.go_btn = QPushButton("跳转")

        # 添加到布局
        pagination_layout.addWidget(QLabel("每页行数:"))
        pagination_layout.addWidget(self.page_size_combo)
        pagination_layout.addStretch()
        pagination_layout.addWidget(self.first_btn)
        pagination_layout.addWidget(self.prev_btn)
        pagination_layout.addWidget(self.page_label)
        pagination_layout.addWidget(self.next_btn)
        pagination_layout.addWidget(self.last_btn)
        pagination_layout.addWidget(QLabel("跳转到:"))
        pagination_layout.addWidget(self.page_edit)
        pagination_layout.addWidget(self.go_btn)

        # 添加到主布局
        layout.addWidget(self.table_view)
        layout.addLayout(pagination_layout)
        self.setLayout(layout)

        # 更新分页状态
        self._update_pagination()

    def _connect_signals(self):
        """连接信号与槽"""
        self.first_btn.clicked.connect(lambda: self._model.setCurrentPage(1))
        self.prev_btn.clicked.connect(self._go_prev_page)
        self.next_btn.clicked.connect(self._go_next_page)
        self.last_btn.clicked.connect(self._go_last_page)
        self.go_btn.clicked.connect(self._go_to_page)
        self.page_size_combo.currentTextChanged.connect(self._change_page_size)
        self._model.pageChanged.connect(self._update_pagination)

    def setModelData(self, data: List[List[Any]], headers: List[str] = None):
        """设置表格数据"""
        # model_data = []
        # for item in data:
        #     model_item = {
        #         "text": item.get("name", ""),
        #         "image": item.get("image_path", ""),
        #         "buttons": {"编辑": {"action": lambda: self._edit_item(item)}, "删除": {"action": lambda: self._delete_item(item)}},
        #     }
        #     model_data.append(model_item)
        self._model.setData(data)
        if headers:
            self._model._headers = headers
        self.table_view.setModel(self._model)
        self._update_pagination()

    def _update_pagination(self):
        """更新分页控件状态"""
        current = self._model.currentPage()
        total = self._model.totalPages()

        self.page_label.setText(f"第 {current}/{total} 页")
        self.page_edit.setText(str(current))

        self.first_btn.setEnabled(current > 1)
        self.prev_btn.setEnabled(current > 1)
        self.next_btn.setEnabled(current < total)
        self.last_btn.setEnabled(current < total)

    def _go_prev_page(self):
        self._model.setCurrentPage(self._model.currentPage() - 1)

    def _go_next_page(self):
        self._model.setCurrentPage(self._model.currentPage() + 1)

    def _go_last_page(self):
        self._model.setCurrentPage(self._model.totalPages())

    def _go_to_page(self):
        page = int(self.page_edit.text())
        self._model.setCurrentPage(page)

    def _change_page_size(self, size_str):
        self._model.setPageSize(int(size_str))
