from PySide6.QtCore import Qt, QRect, QSize
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen, QBrush
from PySide6.QtWidgets import QLabel
import cv2
import numpy as np


def draw_delete_button(painter, delete_button_rect):
    # 绘制删除按钮
    painter.fillRect(delete_button_rect, QColor(169, 169, 169))  # 灰底
    painter.setPen(QColor(255, 255, 255))  # 白色笔
    painter.drawText(delete_button_rect, Qt.AlignmentFlag.AlignCenter, "×")


class SampleLabel(QLabel):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.select_event = None
        self.beforeX = 0
        self.beforeY = 0
        self.edit_enabled = True  # 是否为编辑状态
        self.single_label = []
        self.multiple_labels = []
        self.select_label = []
        self.fixed_height = 0  # 固定高度
        self.move_enabled = False  # 是否为拖拽状态
        self.resize_enabled = False  # 是否为缩放状态
        self.remove_enabled = False  # 是否为移除状态
        self.button_size = 12  # 删除按钮的大小
        self.resize_size = 12  # 缩放按钮的大小
        self.hover_index = None  # 当前鼠标悬停的索引
        self.select_color = None  # 选择颜色
        self.yolo_bbox = None
        self.yolo_bbox_index = None
        self.select_color_event_pos = None
        self._color_click_event = None  # 颜色点击事件
        self.cv_img = None  # cv格式图片
        self.select_color = None  # 选择颜色
        self.COLOR_BGR = {
            "red1": (0, 0, 255),  # 红色
            "red2": (0, 0, 255),  # 红色
            "green": (0, 255, 0),  # 绿色
            "blue": (255, 0, 0),  # 蓝色
            "yellow": (0, 255, 255),  # 黄色
            "orange": (0, 165, 255),  # 橙色
            "purple": (255, 0, 255),  # 紫色
            "pink": (255, 192, 203),  # 粉色
            "black": (0, 0, 0),  # 黑色
            "white": (255, 255, 255),  # 白色
            "cyan": (255, 255, 0),  # 青色
            "brown": (19, 69, 139),  # 棕色
            "gray": (128, 128, 128),  # 灰色
            "gray_white": (255, 255, 255),
        }
        self.COLOR_RANGES = {
            # 无彩色系（优化亮度和饱和度阈值）
            "black": [(0, 0, 0), (180, 255, 50)],  # 亮度<50，去除深灰干扰[2]
            "gray": [(0, 0, 51), (180, 49, 210)],  # 饱和度<30，亮度51-210[7]
            "white": [(0, 0, 211), (180, 49, 255)],  # 亮度>210，饱和度<30[1]
            # 有彩色系（基于HSV色相分区优化）
            "red1": [(0, 50, 50), (10, 255, 255)],  # 标准红色范围[1,2]
            "red2": [(160, 50, 50), (180, 255, 255)],  # 修正红色上限为160-180[1]
            "orange": [(11, 50, 50), (25, 255, 255)],  # 提高饱和度下限至60[4]
            "yellow": [(26, 50, 50), (34, 255, 255)],  # 避免黄绿混合[8]
            "green": [(35, 50, 50), (85, 255, 255)],  # 精确绿色范围35-85[1]
            "cyan": [(86, 50, 50), (95, 255, 255)],  # 新增青色范围[2]
            "blue": [(96, 50, 50), (130, 255, 255)],  # 扩展蓝色上限至130[2]
            "purple": [(131, 50, 50), (159, 255, 255)],  # 精确紫色范围[5]
        }

        self.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        self.setScaledContents(True)

    def setEditabled(self, enable):
        self.edit_enabled = enable

    def SetSelectEvent(self, select_event):
        self.select_event = select_event

    def setCVImage(self, image):
        self.cv_img = image

    def setColor_click_event(self, event):
        self._color_click_event = event

    # 鼠标点击事件
    def mousePressEvent(self, event):
        if not self.edit_enabled:
            return
        self.beforeX = event.x()
        self.beforeY = event.y()

        if event.button() == Qt.MouseButton.LeftButton:
            rect = QRect(*self.single_label)
            self.select_label = self.single_label
            if self._do_action(event, rect):
                return

            for label in self.multiple_labels:
                rect = QRect(*label[:4])
                if self._do_action(event, rect):
                    self.select_label = label
                    if self.remove_enabled:
                        self.remove_label()
                        return
                    if self.select_event is not None:
                        self.select_event(self.select_label)
                    # 修改label层级
                    if label in self.multiple_labels:
                        self.multiple_labels.remove(label)
                        self.multiple_labels.insert(0, label)
                        self.update()
                    return

            # 若开启颜色分区色差，则绘制点击位置区域的颜色轮廓
            if self.select_color is not None:
                self.select_color_event_pos = [event.pos().x(), event.pos().y()]
                for color_name, (lower, upper) in self.COLOR_RANGES.items():
                    if lower[0] <= hsv_mean[0] <= upper[0] and lower[1] <= hsv_mean[1] <= upper[1] and lower[2] <= hsv_mean[2] <= upper[2]:
                        self.select_color = color_name
                        # 裁剪图像
                        hsv_image = cv2.cvtColor(self.cv_img, cv2.COLOR_BGR2HSV)
                        lower_bound = np.array(self.COLOR_RANGES[self.select_color][0])
                        upper_bound = np.array(self.COLOR_RANGES[self.select_color][1])
                        mask = cv2.inRange(hsv_image, lower_bound, upper_bound)
                        kernel = np.ones((5, 5), np.uint8)  # 5x5 的卷积核，可以根据需求调整
                        mask = cv2.dilate(mask, kernel, iterations=1)
                        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                        min_area_threshold = 400
                        # 过滤轮廓
                        contours = [contour for contour in contours if cv2.contourArea(contour) >= min_area_threshold]
                        if len(contours) != 0:
                            # 如果指定了鼠标事件位置，则只绘制最近的轮廓
                            if self.select_color_event_pos is not None:
                                ex, ey = self.select_color_event_pos

                                def sort_contours(contours):
                                    # 按左上角坐标 (x,y) 排序
                                    bounding_boxes = [cv2.boundingRect(c) for c in contours]
                                    (contours, _) = zip(*sorted(zip(contours, bounding_boxes), key=lambda b: (b[1][1], b[1][0])))  # 先按y轴，再按x轴
                                    return contours

                                sorted_contours = sort_contours(contours)
                                for idx, cnt in enumerate(sorted_contours):
                                    if cv2.pointPolygonTest(cnt, (ex, ey), False) > 0:
                                        # 找到第一个包含点的轮廓
                                        x, y, w, h = cv2.boundingRect(cnt)
                                        cx = x + w / 2
                                        cy = y + h / 2
                                        img_h, img_w = self.cv_img.shape[:2]  # 图像高、宽
                                        # 归一化
                                        yolo_x = cx / img_w
                                        yolo_y = cy / img_h
                                        yolo_w = w / img_w
                                        yolo_h = h / img_h

                                        self.yolo_bbox = (yolo_x, yolo_y, yolo_w, yolo_h)
                                        self.yolo_bbox_index = idx  # 这里 idx 是 contours 列表中固定的位置
                                        # print(f"{self.select_color},{self.yolo_bbox_index},{self.yolo_bbox}")
                                        break
                        if self._color_click_event is not None:
                            self._color_click_event(self.select_color, self.yolo_bbox_index)
                        self.update()

    def _do_action(self, event, rect: QRect):
        # 鼠标在矩形右下角，启用resize模式
        if (
            rect.x() + rect.width() - self.resize_size // 2 <= event.pos().x() <= rect.x() + rect.width() + self.resize_size // 2
            and rect.y() + rect.height() - self.resize_size // 2 <= event.pos().y() <= rect.y() + rect.height() + self.resize_size // 2
        ):
            self.resize_enabled = True
        # 判断是否在矩形右上角，执行删除操
        elif (rect.x() + rect.width() - self.button_size // 2 < event.pos().x() < rect.x() + rect.width() + self.button_size // 2) and (
            rect.y() - self.button_size // 2 < event.pos().y() < rect.y() + self.button_size // 2
        ):
            self.remove_enabled = True
        elif rect.contains(event.pos()):
            self.move_enabled = True
        else:
            return False
        return True

    def enterEvent(self, event):
        self.setMouseTracking(True)  # 启用鼠标跟踪
        super().enterEvent(event)

    def mouseReleaseEvent(self, event):
        super().mouseReleaseEvent(event)
        if event.button() == Qt.MouseButton.LeftButton:
            # 释放鼠标，重置标志
            if self.resize_enabled:
                self.resize_enabled = False
            elif self.move_enabled:
                self.move_enabled = False
            self.setCursor(Qt.CursorShape.ArrowCursor)  # 还原为正常箭头光标

    # 鼠标移动事件
    def mouseMoveEvent(self, event):
        if not self.edit_enabled:
            return
        try:
            self.hover_index = None
            rect = QRect(*self.single_label)
            if not self._change_cursor(event, rect):
                for i, label in enumerate(self.multiple_labels):
                    rect = QRect(*label[:4])
                    if self._change_cursor(event, rect):
                        self.hover_index = i
                        break
            self.update()

            # 拖拽改变大小
            if self.resize_enabled:
                # resize模式下，计算矩形的大小
                new_size = QSize(min(event.pos().x(), self.width()) - self.select_label[0], min(event.pos().y(), self.height()) - self.select_label[1])

                # 添加检查确保新大小不小于15x15
                self.select_label[2] = max(new_size.width(), 15)
                if self.fixed_height == 0:  # 仅当固定高度为0时才允许改变高度
                    self.select_label[3] = max(new_size.height(), 15)

                self.update()
                if self.select_event is not None:
                    self.select_event(self.select_label)

            # 移动定位框
            if self.move_enabled:
                self.select_label[0] = self.select_label[0] + (event.x() - self.beforeX)
                self.select_label[1] = self.select_label[1] + (event.y() - self.beforeY)
                self.select_label[0] = min(max(self.select_label[0], 0), self.width() - self.select_label[2])
                self.select_label[1] = min(max(self.select_label[1], 0), self.height() - self.select_label[3])

                self.update()

            self.beforeX = event.x()
            self.beforeY = event.y()
        except Exception as e:
            print(e)

    def _change_cursor(self, event, rect):
        # 鼠标样式
        if (
            rect.x() + rect.width() - self.resize_size // 2 <= event.pos().x() <= rect.x() + rect.width() + self.resize_size // 2
            and rect.y() + rect.height() - self.resize_size // 2 <= event.pos().y() <= rect.y() + rect.height() + self.resize_size // 2
        ):
            self.setCursor(Qt.CursorShape.SizeFDiagCursor)  # 设置鼠标光标为右下角方向的箭头
        elif (
            rect.x() + rect.width() - self.button_size // 2 <= event.pos().x() <= rect.x() + rect.width() + self.button_size // 2
            and rect.y() - self.button_size // 2 <= event.pos().y() <= rect.y() + self.button_size // 2
        ):
            self.setCursor(Qt.CursorShape.PointingHandCursor)
        elif rect.contains(event.pos()):
            self.setCursor(Qt.CursorShape.SizeAllCursor)
        else:
            self.setCursor(Qt.CursorShape.ArrowCursor)
            return False
        return True

    # 绘制事件
    def paintEvent(self, event):
        super().paintEvent(event)

        # 实例画笔
        painter = QPainter(self)

        # 绘制颜色区域轮廓
        self._drawContours(painter)

        if self.single_label:
            painter.setPen(QPen(Qt.GlobalColor.red, 2, Qt.PenStyle.SolidLine))
            rect = QRect(*self.single_label)
            # 绘制蒙版
            painter.drawRect(rect)

            # 绘制删除按钮在右上角
            # delete_button_rect = QRect(rect.x() + rect.width() - self.button_size // 2, rect.y() - self.button_size // 2, self.button_size, self.button_size)

            # draw_delete_button(painter, delete_button_rect)

        for i, label in enumerate(self.multiple_labels):
            if label:
                # 设置画笔
                color = QColor(255, 23, 0) if bool(label[4]) else QColor(255, 165, 0)
                if i != 0:
                    color = color.lighter(90) if self.hover_index == i else color.lighter(80)

                painter.setPen(QPen(color, 2, Qt.PenStyle.SolidLine))
                # 设置填充颜色及透明度
                fill_color = color
                fill_color.setAlphaF(0.2)  # 设置为20%的透明度
                painter.setBrush(QBrush(fill_color))
                rect = QRect(*label[:4])
                # 绘制蒙版
                painter.drawRect(rect)

                if self.edit_enabled and self.hover_index == i:
                    # 绘制删除按钮在右上角
                    delete_button_rect = QRect(rect.x() + rect.width() - self.button_size // 2, rect.y() - self.button_size // 2, self.button_size, self.button_size)
                    draw_delete_button(painter, delete_button_rect)

    def EnableDrawContours(self, enable=False, color_diff_area=None):
        if enable:
            if color_diff_area is not None:
                try:
                    first_key, first_value = next(iter(color_diff_area.items()))
                    self.select_color = first_key.split(",")[0]
                    self.yolo_bbox_index = first_key.split(",")[1]
                    _x, _y, _, _ = first_value[0].strip("()").split(",")
                    h, w = self.cv_img.shape[:2]
                    self.select_color_event_pos = [int(float(_x) * w), int(float(_y) * h)]

                except:
                    self.select_color, _cx, _cy = find_largest_color_area(self.cv_img)
                    self.select_color_event_pos = [int(_cx), int(_cy)]
                    self.yolo_bbox_index = 0
                    # 加入一个判断，如果颜色区域为空，则使用默认颜色
                    hsv_mean = calculate_hsv_mean(self.cv_img, _cx, _cy, size=10)
                    for color_name, (lower, upper) in self.COLOR_RANGES.items():
                        if lower[0] <= hsv_mean[0] <= upper[0] and lower[1] <= hsv_mean[1] <= upper[1] and lower[2] <= hsv_mean[2] <= upper[2]:
                            self.select_color = color_name
                            # 裁剪图像
                            hsv_image = cv2.cvtColor(self.cv_img, cv2.COLOR_BGR2HSV)
                            lower_bound = np.array(self.COLOR_RANGES[self.select_color][0])
                            upper_bound = np.array(self.COLOR_RANGES[self.select_color][1])
                            mask = cv2.inRange(hsv_image, lower_bound, upper_bound)
                            kernel = np.ones((5, 5), np.uint8)  # 5x5 的卷积核，可以根据需求调整
                            mask = cv2.dilate(mask, kernel, iterations=1)
                            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                            min_area_threshold = 400
                            # 过滤轮廓
                            contours = [contour for contour in contours if cv2.contourArea(contour) >= min_area_threshold]
                            if len(contours) != 0:
                                # 如果指定了鼠标事件位置，则只绘制最近的轮廓
                                if self.select_color_event_pos is not None:
                                    ex, ey = self.select_color_event_pos

                                    def sort_contours(contours):
                                        # 按左上角坐标 (x,y) 排序
                                        bounding_boxes = [cv2.boundingRect(c) for c in contours]
                                        (contours, _) = zip(*sorted(zip(contours, bounding_boxes), key=lambda b: (b[1][1], b[1][0])))  # 先按y轴，再按x轴
                                        return contours

                                    sorted_contours = sort_contours(contours)
                                    for idx, cnt in enumerate(sorted_contours):
                                        if cv2.pointPolygonTest(cnt, (ex, ey), False) > 0:
                                            # 找到第一个包含点的轮廓
                                            x, y, w, h = cv2.boundingRect(cnt)
                                            cx = x + w / 2
                                            cy = y + h / 2
                                            img_h, img_w = self.cv_img.shape[:2]  # 图像高、宽
                                            # 归一化
                                            yolo_x = cx / img_w
                                            yolo_y = cy / img_h
                                            yolo_w = w / img_w
                                            yolo_h = h / img_h
                                            self.yolo_bbox = (yolo_x, yolo_y, yolo_w, yolo_h)

            else:
                self.select_color, _, _ = find_largest_color_area(self.cv_img)
            if self._color_click_event is not None:
                self._color_click_event(self.select_color, self.yolo_bbox_index)
        else:
            self.select_color_event_pos = None
            self.select_color = None
        self.update()

    def _drawContours(self, painter):
        if self.select_color is not None:
            # if color_before is not None:
            #     self.color = color_before
            # 裁剪图像
            hsv_image = cv2.cvtColor(self.cv_img, cv2.COLOR_BGR2HSV)
            lower_bound = np.array(self.COLOR_RANGES[self.select_color][0])
            upper_bound = np.array(self.COLOR_RANGES[self.select_color][1])
            mask = cv2.inRange(hsv_image, lower_bound, upper_bound)
            kernel = np.ones((5, 5), np.uint8)  # 5x5 的卷积核，可以根据需求调整
            # mask = cv2.medianBlur(mask, 5)
            # mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)  # 闭运算
            # mask = cv2.erode(mask, kernel, iterations=1)
            mask = cv2.dilate(mask, kernel, iterations=1)

            # 找到 mask 的轮廓
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            # 计算过滤的最小面积阈值
            # min_area_threshold = (self.cv_img.shape[0] * self.cv_img.shape[1]) / 900
            min_area_threshold = 400
            # 过滤轮廓
            contours = [contour for contour in contours if cv2.contourArea(contour) >= min_area_threshold]
            if len(contours) != 0:
                # 如果指定了鼠标事件位置，则只绘制最近的轮廓
                if self.select_color_event_pos is not None:
                    ex, ey = self.select_color_event_pos

                    def min_dist_to_contour(contour):
                        distances = np.sqrt(np.sum((contour[:, 0, :] - np.array([ex, ey])) ** 2, axis=1))
                        return np.min(distances)

                    # 根据轮廓中心 x 坐标进行排序，用于编号
                    contour_centers = [(i, cv2.minAreaRect(cnt)[0][0]) for i, cnt in enumerate(contours)]
                    contour_centers.sort(key=lambda x: x[1])  # 按中心点 x 坐标排序
                    # 编号字典：编号 -> contour
                    indexed_contours = {idx: contours[i] for idx, (i, _) in enumerate(contour_centers)}
                    # 找出点击点最近的轮廓
                    sorted_contours = list(indexed_contours.values())
                    sorted_contours.sort(key=min_dist_to_contour)
                    closest_contour = sorted_contours[0]
                    contours = [closest_contour]

                # 开始使用 QPainter 绘制
                painter.setRenderHint(QPainter.RenderHint.Antialiasing)  # 抗锯齿
                # 设置画笔和填充样式
                for contour in contours:
                    # 将 OpenCV 轮廓转换为 QPainterPath
                    path = QPainterPath()
                    path.moveTo(contour[0][0][0], contour[0][0][1])  # 移动到第一个点
                    for point in contour[1:]:
                        path.lineTo(point[0][0], point[0][1])  # 连线
                    path.closeSubpath()  # 闭合路径
                    # 设置填充颜色为 20% 透明度
                    _color = self.COLOR_BGR[self.select_color]
                    # fill_color = QColor(_color[2],_color[1],_color[0])  # 橙色
                    fill_color = QColor(210, 180, 140)  # 橙色
                    fill_color.setAlphaF(0.3)  # 设置透明度为 20%
                    painter.setBrush(QBrush(fill_color))
                    # 设置边框颜色
                    edge_color = QColor(_color[2], _color[1], _color[0])
                    # edge_color = QColor(255,0,0)
                    painter.setPen(QPen(edge_color, 2, Qt.PenStyle.SolidLine))
                    # 绘制轮廓
                    painter.drawPath(path)

    def add_single_label(self, label=None):
        if len(self.single_label) > 0:
            return

        if label is None:
            self.single_label = [0, 0, 60, 30]
        else:
            self.single_label = label

        self.select_label = self.single_label
        if self.select_event is not None:
            self.select_event(self.select_label)

        self.update()

    def add_multiple_label(self, labels=None, is_not_detect=True):
        if labels is None:
            self.multiple_labels.append([0, 0, 60, 30, is_not_detect])
        else:
            self.multiple_labels = labels

        if len(self.multiple_labels) > 0:
            self.select_label = self.multiple_labels[-1]
            if self.select_event is not None:
                self.select_event(self.select_label)
        self.update()

    def remove_label(self):
        if self.select_label in self.multiple_labels:
            self.multiple_labels.remove(self.select_label)
            if len(self.multiple_labels) > 0:
                self.select_label = self.multiple_labels[-1]
            else:
                self.select_label = None
            if self.select_event is not None:
                self.select_event(self.select_label)
        else:
            self.select_label.clear()
        self.remove_enabled = False
        self.update()

    def move_label(self, dx, dy):
        if self.select_label:
            self.select_label[0] += dx
            self.select_label[1] += dy
            self.select_label[0] = min(max(self.select_label[0], 0), self.width() - self.select_label[2])
            self.select_label[1] = min(max(self.select_label[1], 0), self.height() - self.select_label[3])
            self.update()

    def resize_label(self, w, h):
        if self.select_label and (self.select_label[2] != w or self.select_label[3] != h):
            self.select_label[2] = max(min(w, self.width()), 15)
            self.select_label[3] = max(min(h, self.height()), 15)
            self.update()

    def fix_height(self, h):
        self.fixed_height = h
        if self.select_label and self.select_label[3] != h:
            self.select_label[3] = max(min(h, self.height()), 15)
            self.update()
            if self.select_event is not None:
                self.select_event(self.select_label)
