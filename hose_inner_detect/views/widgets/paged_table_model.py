from PySide6.QtCore import QAbstractTableModel, Qt, QModelIndex, Signal
from typing import Any, List, Tuple


class PagedTableModel(QAbstractTableModel):
    """支持分页的高性能表格模型"""

    pageChanged = Signal(int)  # 当前页码变化信号

    def __init__(self, data: List[List[Any]] = None, headers: List[str] = None, rows_per_page: int = 20, parent=None):
        super().__init__(parent)
        self._raw_data = data or []
        self._headers = headers or []
        self._rows_per_page = rows_per_page
        self._current_page = 1
        self._sort_column = -1
        self._sort_order = Qt.AscendingOrder

    def rowCount(self, parent=QModelIndex()) -> int:
        """返回当前页的行数"""
        start, end = self._get_page_range()
        return min(self._rows_per_page, len(self._raw_data) - start)

    def columnCount(self, parent=QModelIndex()) -> int:
        """返回列数"""
        return len(self._headers) if self._headers else (len(self._raw_data[0]) if self._raw_data else 0)

    def data(self, index: QModelIndex, role: int = Qt.DisplayRole) -> Any:
        """返回单元格数据"""
        if not index.isValid() or role != Qt.DisplayRole:
            return None

        row = index.row() + (self._current_page - 1) * self._rows_per_page
        if row >= len(self._raw_data):
            return None

        return str(self._raw_data[row][index.column()])

    def headerData(self, section: int, orientation: Qt.Orientation, role: int = Qt.DisplayRole) -> Any:
        """返回表头数据"""
        if role == Qt.DisplayRole and orientation == Qt.Horizontal:
            return self._headers[section] if section < len(self._headers) else f"列 {section + 1}"
        return None

    def sort(self, column: int, order: Qt.SortOrder = Qt.AscendingOrder):
        """排序功能实现"""
        self._sort_column = column
        self._sort_order = order

        if 0 <= column < self.columnCount():
            self._raw_data.sort(key=lambda x: x[column], reverse=order == Qt.DescendingOrder)
            self.layoutChanged.emit()

    def setData(self, data: List[List[Any]]):
        """设置新数据并重置分页"""
        self.beginResetModel()
        self._raw_data = data
        self._current_page = 1
        self.endResetModel()
        self.pageChanged.emit(1)

    def setPageSize(self, size: int):
        """设置每页行数"""
        if size > 0 and size != self._rows_per_page:
            self._rows_per_page = size
            self.layoutAboutToBeChanged.emit()
            self.layoutChanged.emit()
            self.pageChanged.emit(self._current_page)

    def currentPage(self) -> int:
        """获取当前页码"""
        return self._current_page

    def totalPages(self) -> int:
        """计算总页数"""
        return max(1, (len(self._raw_data) + self._rows_per_page - 1) // self._rows_per_page)

    def setCurrentPage(self, page: int):
        """跳转到指定页"""
        if 1 <= page <= self.totalPages() and page != self._current_page:
            self._current_page = page
            self.layoutAboutToBeChanged.emit()
            self.layoutChanged.emit()
            self.pageChanged.emit(page)

    def _get_page_range(self) -> Tuple[int, int]:
        """获取当前页的数据范围"""
        start = (self._current_page - 1) * self._rows_per_page
        end = min(start + self._rows_per_page, len(self._raw_data))
        return start, end
