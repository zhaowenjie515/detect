from ultralytics import YOLO
import os
import random
import shutil


class YOLODefectPredictor:
    # 初始化默认参数，新增用户指定的过滤参数
    def __init__(
            self,
            val_img_dir=r"D:\deeplearning\can_surface_defect-master_2\net\dd10\images\val",
            model_path=r"D:\deeplearning\can_surface_defect-master_2\net\best0.76.pt",
            custom_save_dir=r"D:\deeplearning\can_surface_defect-master_2\result",
            conf_thresh=0.4,  # 置信度阈值
            iou_thresh=0.8,
            max_det=300,
            img_count=1,  # 随机抽取图片数量
            area_threshold=10,  # 新增：小面积缺陷过滤阈值
            include_baixian=True  # 新增：是否包含白线缺陷
    ):
        self.VAL_IMG_DIR = val_img_dir
        self.MODEL_PATH = model_path
        self.CUSTOM_SAVE_DIR = custom_save_dir
        self.SUPPORTED_FORMATS = (".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff")
        self.CONF_THRESH = conf_thresh
        self.IOU_THRESH = iou_thresh
        self.MAX_DET = max_det
        self.img_count = img_count  # 检测图片数量
        self.AREA_THRESHOLD = area_threshold  # 小面积缺陷过滤阈值
        self.INCLUDE_BAIXIAN = include_baixian  # 是否包含白线缺陷

        # 缺陷类别映射（12类，与业务一致）
        self.class_names = {
            0: "wuquexian",
            1: "aoxian",
            2: "heidian",
            3: "jiandian",
            4: "kaihua",
            5: "queliao",
            6: "banmo",
            7: "duoliao",
            8: "jiahan",
            9: "zhezhou",
            10: "baixian",
            11: "sanjiao"
        }

    def ensure_dir(self, dir_path):
        """确保保存目录存在"""
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)
            print(f"创建保存目录：{dir_path}")

    def calculate_bbox_area(self, bbox):
        """计算单个边界框的面积（xyxy格式）"""
        x1, y1, x2, y2 = bbox
        width = x2 - x1
        height = y2 - y1
        return width * height

    def detect_val_random_image(self):
        """核心检测函数：随机选指定数量图片+检测+过滤（面积/白线）+统计数量/面积+保存结果"""
        print("\n===== 路径校验 =====")
        if not os.path.exists(self.VAL_IMG_DIR):
            print(f"错误：val图片目录不存在 → {self.VAL_IMG_DIR}")
            return [0] * 12, {i: [] for i in range(12)}, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
        if not os.path.exists(self.MODEL_PATH):
            print(f"错误：模型文件不存在 → {self.MODEL_PATH}")
            return [0] * 12, {i: [] for i in range(12)}, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0

        # 初始化保存目录
        self.ensure_dir(self.CUSTOM_SAVE_DIR)

        # 获取val文件夹下所有图片文件
        img_files = [
            os.path.join(self.VAL_IMG_DIR, fname)
            for fname in os.listdir(self.VAL_IMG_DIR)
            if fname.lower().endswith(self.SUPPORTED_FORMATS)
        ]

        # 校验图片数量
        print(f"在val目录找到 {len(img_files)} 张图片")
        if not img_files:
            print(f"错误：在 {self.VAL_IMG_DIR} 中未找到任何图片文件！")
            return [0] * 12, {i: [] for i in range(12)}, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0

        # 随机抽取指定数量的图片（最多取现有图片数）
        select_count = min(self.img_count, len(img_files))  # 实际选中的图片数
        selected_imgs = random.sample(img_files, select_count)
        print(f"\n随机选中 {select_count} 张图片：{[os.path.basename(img) for img in selected_imgs]}")

        # 加载YOLO模型
        try:
            model = YOLO(self.MODEL_PATH)
        except Exception as e:
            print(f"模型加载失败：{e}")
            return [0] * 12, {i: [] for i in range(12)}, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0

        # 初始化全局统计变量
        total_defect_count = [0] * 12  # 所有图片各类型缺陷总数
        total_defect_areas = {i: [] for i in range(12)}  # 所有图片各类型面积列表
        ng_nums = 0  # 不良品数
        # 初始化指定类别统计
        hd_nums = 0  # 2类黑点
        jd_num = 0  # 3类尖点
        gtkh_num = 0  # 4类开花
        slbz_num = 0  # 5类缺料
        bm_num = 0  # 6类斑磨
        dl_num = 0  # 7类多料
        jh_num = 0  # 8类假焊
        zz_num = 0  # 9类折皱
        hf_num = 0  # 10类白线
        gw_num = 0  # 11类三角

        # 遍历选中的每张图片
        for img_path in selected_imgs:
            img_name = os.path.basename(img_path)
            print(f"\n处理图片：{img_path} =====")

            # 对单张图片执行预测
            print("开始预测")
            results = model.predict(
                source=img_path,
                save=True,
                save_dir="temp_predict",
                show=False,
                conf=self.CONF_THRESH,  # 使用传入的置信度阈值
                iou=self.IOU_THRESH,
                max_det=self.MAX_DET,
            )

            # 保存预测结果图片
            if results and len(results) > 0:
                temp_result_path = os.path.join("temp_predict", img_name)
                if os.path.exists(temp_result_path):
                    target_result_path = os.path.join(self.CUSTOM_SAVE_DIR, img_name)
                    shutil.move(temp_result_path, target_result_path)
                    print(f"带检测框的图片已保存到：{target_result_path}")
                # 删除临时目录
                if os.path.exists("temp_predict"):
                    shutil.rmtree("temp_predict")
                    print("清理临时目录完成")

            # 解析单张图片的预测结果（新增过滤逻辑）
            img_defect_count = [0] * 12
            img_defect_areas = {i: [] for i in range(12)}
            if results and len(results) > 0:
                result = results[0]
                if result.boxes is not None:
                    cls_indices = result.boxes.cls.cpu().numpy().astype(int)
                    bboxes = result.boxes.xyxy.cpu().numpy()
                    confs = result.boxes.conf.cpu().numpy()

                    # 遍历检测框统计（新增过滤：面积+白线+置信度）
                    for cls_idx, bbox, conf in zip(cls_indices, bboxes, confs):
                        if 0 <= cls_idx <= 11:
                            # 过滤1：置信度低于阈值的不计入
                            if conf < self.CONF_THRESH:
                                continue
                            # 过滤2：小面积缺陷不计入
                            area = self.calculate_bbox_area(bbox)
                            if area < self.AREA_THRESHOLD:
                                print(
                                    f"过滤小面积缺陷：{self.class_names[cls_idx]}，面积={area:.2f} < 阈值={self.AREA_THRESHOLD}")
                                continue
                            # 过滤3：白线缺陷是否参与统计
                            if cls_idx == 10 and not self.INCLUDE_BAIXIAN:
                                print(f"过滤白线缺陷：面积={area:.2f}")
                                continue

                            # 所有过滤通过后，才统计
                            img_defect_count[cls_idx] += 1
                            img_defect_areas[cls_idx].append(area)

            # 统计单张图片是否为不良品
            img_total_defects = sum(img_defect_count)
            if img_total_defects > 0:
                ng_nums += 1

            # 输出单张图片统计
            print(f"\n{img_name} 缺陷检测统计（已过滤）")
            print(f"该图片总计检测到缺陷：{img_total_defects} 个")
            for cls_idx in range(12):
                count = img_defect_count[cls_idx]
                areas = img_defect_areas[cls_idx]
                if count > 0:
                    print(f"- {self.class_names[cls_idx]}: {count} 个，面积分别为：{[round(a, 2) for a in areas]}")

            # 累加到全局统计
            for cls_idx in range(12):
                total_defect_count[cls_idx] += img_defect_count[cls_idx]
                total_defect_areas[cls_idx].extend(img_defect_areas[cls_idx])

            # 累加指定类别统计
            hd_nums += img_defect_count[2]
            jd_num += img_defect_count[3]
            gtkh_num += img_defect_count[4]
            slbz_num += img_defect_count[5]
            bm_num += img_defect_count[6]
            dl_num += img_defect_count[7]
            jh_num += img_defect_count[8]
            zz_num += img_defect_count[9]
            hf_num += img_defect_count[10] if self.INCLUDE_BAIXIAN else 0  # 白线统计适配
            gw_num += img_defect_count[11]

        # 输出全局统计结果
        total_all_defects = sum(total_defect_count)
        print(f"\n===== 所有 {select_count} 张图片预测完成！=====")
        print(f"总计检测到缺陷：{total_all_defects} 个")
        print(f"不良品数：{ng_nums} 张")

        # 返回扩展后的统计结果
        return (
            total_defect_count,
            total_defect_areas,
            ng_nums,
            hd_nums,
            jd_num,
            gtkh_num,
            slbz_num,
            bm_num,
            dl_num,
            jh_num,
            zz_num,
            hf_num,
            gw_num,
            select_count
        )


if __name__ == "__main__":
    # 测试用例：使用用户指定参数
    predictor = YOLODefectPredictor(
        img_count=3,  # 随机抽3张
        conf_thresh=0.4,  # 置信度阈值0.4
        area_threshold=10,  # 小面积过滤阈值10
        include_baixian=True  # 包含白线
    )
    print("开始检测")
    predictor.detect_val_random_image()