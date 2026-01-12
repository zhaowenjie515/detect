from PySide6.QtWidgets import QApplication
import random

from views.widgets.paged_table_view import PagedTableView


def generate_test_data(row_count=1000, col_count=5):
    """生成测试数据"""
    return [[f"行{i+1}"] + [random.randint(1, 10000) for _ in range(col_count - 1)] for i in range(row_count)]


if __name__ == "__main__":
    app = QApplication([])

    # 创建分页表格
    table = PagedTableView()
    table.setWindowTitle("高性能分页表格")
    table.resize(800, 600)

    # 设置数据
    # headers = ["ID", "数值1", "数值2", "数值3", "数值4"]
    # data = generate_test_data(1000, len(headers))
    # table.setModelData(data, headers)

    test_data = [
        ["产品1", "c1", r"D:\pyside6-project-template\templates\250407133110.jpg", 1001],
        ["产品2", "c2", r"D:\pyside6-project-template\templates\250318153804.jpg", 1002],
    ]
    table.setModelData(test_data)

    table.show()
    app.exec()
