from PySide6.QtWidgets import QGraphicsEllipseItem, QGraphicsTextItem
from PySide6.QtCharts import QChart, QChartView, QPieSeries, QPieSlice
from PySide6.QtGui import QPainter, QColor, QFont, QPen
from PySide6.QtCore import QTimer, Qt, QMargins, QRectF
from functools import partial
from typing import List, Tuple


class PieChartView(QChartView):
    """
    自定义饼图视图组件（带居中图例标签）
    功能：
    1. 支持动态更新数据
    2. 自定义图例显示（标签居中）
    3. 悬停高亮效果
    4. 自适应布局
    """

    def __init__(self, parent=None):
        super().__init__(parent)

        self.labels = []

        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setContentsMargins(0, 0, 0, 0)

        # 初始化图表
        self.chart: QChart = QChart()
        self.chart.setObjectName("chart")
        self.chart.setMargins(QMargins(0, 40, 0, 0))
        self.chart.setContentsMargins(0, 0, 0, 0)
        self.chart.setBackgroundRoundness(0)
        self.chart.layout().setContentsMargins(0, 0, 0, 0)
        self.chart.legend().hide()
        self.setChart(self.chart)

        # 饼图系列
        self.series: QPieSeries = QPieSeries()
        self.series.setPieSize(0.6)  # 饼图大小占视图的60%
        self.chart.addSeries(self.series)

        # 图例项存储
        self.legend_items: List[Tuple[QGraphicsEllipseItem, QGraphicsTextItem]] = []

        # 当前悬停的切片索引
        self.hovered_index = -1

    def set_data(self, data: List[Tuple[str, float]], colors: List[Tuple[int, int, int]]):
        """
        设置饼图数据
        :param data: [(标签1, 值1), (标签2, 值2), ...]
        :param colors: [(R,G,B), ...] 每个切片的颜色
        """
        self.series.clear()
        # self.clear_legend()
        self.data = data
        # 添加切片数据
        for (label, value), color in zip(data, colors):
            self.labels.append(label)
            self.series.append("0", value)
            slice: QPieSlice = self.series.slices()[-1]
            slice.setBrush(QColor(*color))
            slice.setPen(QPen(Qt.PenStyle.NoPen))
            slice.setLabelFont(QFont("Microsoft YaHei", 8))
            slice.setLabelColor(QColor(80, 80, 80))
            slice.setLabelVisible(True)
            slice.hovered.connect(partial(self.handle_slice_hover, len(self.series.slices()) - 1))

        # 创建自定义图例
        # self.create_custom_legend()

        # 更新标签百分比
        self.update_percentages()

    def update_percentages(self):
        """更新所有切片的百分比标签"""
        total = sum(slice.value() for slice in self.series.slices())
        if total == 0:
            return

        for slice in self.series.slices():
            if slice.value() == 0:
                slice.setLabelVisible(False)
                continue
            percentage = slice.value() / total * 100
            slice.setLabel(f"{percentage:.2f}%")

    def handle_slice_hover(self, index: int, hovered: bool):
        """
        处理切片悬停事件
        :param index: 切片索引
        :param hovered: 是否悬停
        """
        if len(self.series.slices()) == 0:
            return
        slice: QPieSlice = self.series.slices()[index]

        def update_exploded():
            slice.setExploded(hovered)
            slice.setExplodeDistanceFactor(0.02)

        if hovered:
            self.hovered_index = index
            slice.setLabelFont(QFont("Microsoft YaHei", 9, QFont.Weight.Bold))
            QTimer.singleShot(150, update_exploded)
        else:
            self.hovered_index = -1
            slice.setLabelFont(QFont("Microsoft YaHei", 8))
            update_exploded()

        # 更新图例高亮
        self.update_legend_highlight()

    def create_custom_legend(self):
        """创建自定义图例（每行图例项居中显示）"""
        self.clear_legend()

        # 获取图表场景
        scene = self.scene()
        if scene is None:
            return

        # 图例布局参数
        circle_size = 12  # 颜色圆点的大小
        row_height = 20  # 每行的高度
        margin = 5  # 图例与视图边缘的间距
        text_padding = 5  # 文本与圆点的间距
        item_spacing = 15  # 图例项之间的间距

        # 计算每行最大显示图例个数(以4字为例)
        test_label = QGraphicsTextItem("测试图例")
        test_label.setFont(QFont("宋体", 8))
        item_width = circle_size + text_padding + test_label.boundingRect().width() + item_spacing
        max_items_per_row = max(1, int(self.width() // item_width))  # 确保至少1个

        # 计算总图例项数量和行数
        total_items = len(self.labels)
        num_rows = max(1, (total_items + max_items_per_row - 1) // max_items_per_row)  # 确保至少1行

        # 预计算每个图例项的宽度
        item_widths = []
        for i, slice in enumerate(self.series.slices()):
            label = QGraphicsTextItem(self.labels[i])
            label.setFont(QFont("宋体", 8))
            item_width = circle_size + text_padding + label.boundingRect().width()
            item_widths.append(item_width)

        # 添加图例项
        current_item = 0
        for row in range(num_rows):
            # 确保items_in_row是整数
            items_in_row = int(min(max_items_per_row, total_items - current_item))

            # 确保切片索引是整数
            start_idx = int(current_item)
            end_idx = int(current_item + items_in_row)

            # 计算当前行所有图例项的总宽度
            row_width = sum(item_widths[start_idx:end_idx]) + max(0, (items_in_row - 1)) * item_spacing

            # 计算起始x坐标（居中）
            start_x = max(0, (self.width() - row_width) / 2)

            # 添加当前行的图例项
            x = start_x
            for i in range(items_in_row):
                if current_item >= total_items:
                    break

                slice = self.series.slices()[int(current_item)]
                y = margin + row * row_height

                # 创建颜色圆点
                circle = QGraphicsEllipseItem(QRectF(0, 0, circle_size, circle_size))
                circle.setBrush(slice.brush())
                circle.setPen(QPen(Qt.PenStyle.NoPen))
                circle.setPos(x, y + (row_height - circle_size) / 2)
                scene.addItem(circle)

                # 创建标签文本
                label = QGraphicsTextItem(self.labels[current_item])
                font = QFont("宋体", 8, QFont.Weight.Bold if current_item == self.hovered_index else QFont.Weight.Normal)
                label.setFont(font)
                label.setDefaultTextColor(QColor(80, 80, 80))
                label.setPos(x + circle_size + text_padding, y)
                scene.addItem(label)

                # 存储图例项
                self.legend_items.append((circle, label))

                # 更新下一个图例项的x位置
                x += item_widths[int(current_item)] + item_spacing
                current_item += 1

    def update_legend_highlight(self):
        """更新图例高亮状态"""
        for i, (circle, label) in enumerate(self.legend_items):
            if i < len(self.series.slices()):
                font = QFont("宋体", 8, QFont.Weight.Bold if i == self.hovered_index else QFont.Weight.Normal)
                label.setFont(font)

                # 重新计算居中位置（防止字体变化影响布局）
                # text_width = label.boundingRect().width()
                # current_pos = label.pos()
                # item_width = self.width() / 4  # 假设每行4个
                # text_x = current_pos.x() + (label.boundingRect().width() - text_width) / 2
                # label.setPos(text_x, current_pos.y())

    def clear_legend(self):
        """清除所有图例项"""
        scene = self.scene()
        if scene is not None:
            for circle, label in self.legend_items:
                scene.removeItem(circle)
                scene.removeItem(label)
        self.legend_items = []

    def resizeEvent(self, event):
        """处理窗口大小变化事件"""
        super().resizeEvent(event)
        self.create_custom_legend()
