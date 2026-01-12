# 系统内置模块导入
from enum import Enum
from pathlib import Path
import shutil

import cv2
import numpy as np
from peewee import fn
from loguru import logger
from PySide6.QtGui import QImage
from PySide6.QtCore import QLocale, Signal, QTimer, QDateTime, Slot

# 项目配置及核心服务导入
from config.config import SYS_ANOMALIB_MODEL_FOLDER
from core.proxy.proxy_obj import ProxyObj
from core.services.anomalib_service import AnomalibServiceSingleton
from core.services.camera_service import CameraServiceSingleton  # 相机服务（已注释相关调用）
from core.services.config_service import ConfigServiceSingleton
from core.services.db_service import DBService
from core.services.detect_service import DetectServiceSingleton
from core.services.plc_service import PLCServiceSingleton
from core.services.detect_result import DetectResult
from core.services.save_service import SaveServiceSingleton
from core.workers.detect_worker import DETECTMSG
from core.workers.plc_worker import PLC_RECIVE_MSG_TYPE
from db.models import Product
from db.product_config import ProductConfig
from views.vvms.base_vm import BaseViewModel

# 设置本地化语言为中文（中国）
locale = QLocale(QLocale.Language.Chinese, QLocale.Country.China)


# 检测状态更新信号枚举类
class EnableUpdateSignal(Enum):
    START_DETECT = 0  # 开始检测信号
    STOP_DETECT = 1  # 停止检测信号


# 主视图模型类，继承自基础视图模型
class MainViewModel(BaseViewModel):
    # 信号定义：更新定位图像
    image_updated = Signal(QImage)
    # 信号定义：更新产品列表
    produsts_updated = Signal(list)

    def __init__(self):
        """初始化主视图模型"""
        super().__init__()
        # 初始化各核心服务单例
        self._plc_service = PLCServiceSingleton().service  # PLC通信服务
        # 相机服务（已注释，禁用相机相关功能）
        # self._camera_service = CameraServiceSingleton().service
        self._detect_service = DetectServiceSingleton().service  # 检测算法服务
        self._save_service = SaveServiceSingleton().service  # 检测结果保存服务
        self._config_service = ConfigServiceSingleton().service  # 系统配置服务
        # self._anomalib_service = AnomalibServiceSingleton().service  # 异常检测服务（暂未启用）

        # 监听anomalib模型初始化信号（暂未启用）
        # self._anomalib_service.anomalib_update.connect(self._init_anomalib)

        # 当前选中产品的配置对象
        self._current_product_config: ProductConfig = None
        self._is_detecting = False  # 实时检测状态：是否正在检测
        self._is_detecting_cache = False  # 检测状态缓存：用于断连后恢复

        # 产品基础信息（ProxyObj用于双向绑定UI）
        self.product_id = None  # 当前选中产品ID
        self.name = ProxyObj()  # 产品名称
        self.code = ProxyObj()  # 产品编码
        self.length = ProxyObj()  # 产品长度
        self.diameter = ProxyObj()  # 产品直径
        self.ng_nums = ProxyObj()  # 不良品数量
        self.total = ProxyObj()  # 累计检测总数
        self.current_time = ProxyObj()  # 当前系统时间

        # 检测参数配置（ProxyObj用于双向绑定UI）
        self.hd_area = ProxyObj()  # 黑点面积阈值
        self.hfbx_enable = ProxyObj()  # 焊缝白线检测开关
        self.gw_enable = ProxyObj()  # 管尾检测开关
        self.match_thres = ProxyObj()  # 图像匹配置信度阈值

        # 各类不良品计数
        self.hd_num = 0  # 黑点不良数
        self.jd_num = 0  # 节点不良数
        self.gtkh_num = 0  # 管头开口不良数
        self.slbz_num = 0  # 商标不良数
        self.bm_num = 0  # 编码不良数
        self.dl_num = 0  # 滴落不良数
        self.jh_num = 0  # 划痕不良数
        self.zz_num = 0  # 杂质不良数
        self.hfbx_num = 0  # 焊缝白线不良数
        self.gw_num = 0  # 管尾不良数

    def load_time(self):
        """初始化定时器，每秒更新系统时间"""
        # 创建定时器对象
        self.timer = QTimer()
        # 绑定定时器超时信号到时间更新方法
        self.timer.timeout.connect(self._update_time)
        # 启动定时器（1000ms = 1秒）
        self.timer.start(1000)

    def _update_time(self):
        """私有方法：更新当前时间并格式化显示"""
        # 格式化为中文格式的日期时间字符串（年-月-日 时:分:秒 星期几）
        self.current_time.data = locale.toString(QDateTime.currentDateTime(), "yyyy-MM-dd hh:mm:ss dddd")

    def load_product_list(self, update=False):
        """
        加载产品列表并初始化当前选中产品的配置
        :param update: 是否为更新操作（用于区分首次加载/重新加载）
        """
        # 从数据库获取所有产品列表
        products: list[Product] = DBService.get_products()

        # 无产品数据时初始化默认值
        if not products:
            self._current_product_config = None
            self.name.data = "---"  # 产品名称默认值
            self.code.data = None  # 产品编码默认值
            self.length.data = 0  # 产品长度默认值
            self.ng_nums.data = 0  # 不良品数默认值
            self.total.data = 0  # 检测总数默认值
            self.hd_area.data = 0.0  # 黑点面积阈值默认值
            self.hfbx_enable.data = "---"  # 焊缝白线检测默认值
            self.gw_enable.data = "---"  # 管尾检测默认值
            self.match_thres.data = 0.0  # 匹配置信度默认值
            self.image_updated.emit(None)  # 发送空图像更新信号

        # 有产品数据时加载选中产品的配置
        else:
            for group in products:
                product: Product = group[0]
                # 仅加载激活状态的产品
                if product.state:
                    self.product_id = product.id  # 记录当前产品ID
                    # 处理产品配置（加载模板、创建掩膜等）
                    self._current_product_config = self._process_product_config(product.parameter.productConfig)

                    # 更新产品基础信息
                    self.total.data = product.total
                    self.ng_nums.data = product.ng_nums
                    self.name.data = product.name
                    self.code.data = product.code
                    self.length.data = product.length
                    self.diameter.data = product.diameter

                    # 更新检测参数
                    self.hd_area.data = self._current_product_config.hd_area
                    self.match_thres.data = self._current_product_config.match_thres

                    # 更新各类不良品计数
                    self.hd_num = product.hd_num
                    self.jd_num = product.jd_num
                    self.gtkh_num = product.gtkh_num
                    self.slbz_num = product.slbz_num
                    self.bm_num = product.bm_num
                    self.dl_num = product.dl_num
                    self.jh_num = product.jh_num
                    self.zz_num = product.zz_num
                    self.hfbx_num = product.hfbx_num
                    self.gw_num = product.gw_num

                    # 更新检测开关状态显示（开启/关闭）
                    self.hfbx_enable.data = "开启" if self._current_product_config.hfbx_enable else "关闭"
                    self.gw_enable.data = "开启" if self._current_product_config.gw_enable else "关闭"

                    # 打印检测参数日志
                    logger.info(
                        f"""黑点面积阈值：{self.hd_area.data:.2f},匹配置信度：{self.match_thres.data:.2f}, 焊缝白线检测：{self.hfbx_enable.data}, 管尾检测：{self.gw_enable.data}"""
                    )

                    # 删除临时文件（清理缓存）
                    tempfiles = Path("temp").glob("*")
                    for temp in tempfiles:
                        temp.unlink()

                    # 同步相机配置（已注释，禁用相机功能）
                    # if not update:
                    #     self._camera_service.change_camera_config(product.cameraConfig)

                    # 同步检测参数到检测服务
                    self._detect_service.recive_message(
                        {
                            "type": DETECTMSG.DETECT_PARAMS,
                            "detect_param": self._current_product_config,
                            "resolution": self._config_service.get_lateral_resolution(
                                self._current_product_config.length),
                            "product_id": product.id,
                        }
                    )

                    # 同步PLC参数（延迟/间隔时间）
                    self._plc_service.send_child_message(
                        {"type": PLC_RECIVE_MSG_TYPE.CQ_PARAM, "cq_time": product.cq_time,
                         "cq_delay": product.cq_delay})

                    # 开启Anomalib检测服务（暂未启用）
                    # if product.anomalib_enable:
                    #     self._anomalib_service.set_id_code(product.id, product.code)

                    # 打印产品加载日志
                    logger.info(f">>>>产品号：{self.name.data}--{self.code.data}")

        # 发送产品列表更新信号
        self.produsts_updated.emit(products)

    def _process_product_config(self, product: ProductConfig):
        """
        处理产品配置：加载模板图片、创建非检测区域掩膜
        :param product: 产品配置对象
        :return: 处理后的产品配置对象
        """
        try:
            # 读取模板图片（彩色）
            _template_clor = cv2.imread(str(Path(product.template)))

            # 创建非检测区域掩膜（初始化全白）
            not_detect_area = product.not_detects
            h, w = _template_clor.shape[:2]
            mask = np.ones((h, w), dtype=np.uint8) * 255

            # 遍历所有非检测区域，设置为黑色（0）
            for area in not_detect_area:
                x, y, w, h = area[:4]
                mask[int(y): int(y) + int(h), int(x): int(x + w)] = 0  # 非检测区域置0

            # 保存掩膜和彩色模板到产品配置
            product.not_detect_mask = mask
            product.template_clor = _template_clor

        except Exception as e:
            # 捕获模板读取异常并记录日志
            logger.error(f"读取模板图片失败：{e}")

        return product

    def search_products(self, keyword: str = ""):
        """
        根据关键词搜索产品
        :param keyword: 搜索关键词（产品名称/编码）
        """
        # 从数据库搜索产品
        products: list[Product] = DBService.get_products(keyword)
        # 发送产品列表更新信号
        self.produsts_updated.emit(products)

    def start_detect(self, auto=False):
        """
        启动检测流程
        :param auto: 是否为自动恢复启动（断连后）
        """
        # 校验启动条件：手动启动需选择产品 | 自动启动需缓存检测状态为True
        if (not auto and self.code.data is not None) or (auto and self._is_detecting_cache):

            # 启动相机采集（已注释，禁用相机功能）
            # ok = self._camera_service.start_grab_with_callback()
            # if not ok:
            #     self.emit_warn("相机连接失败，请检查相机连接后重试")
            #     return

            # 向PLC发送：开启信号接收
            self._plc_service.send_child_message({"type": PLC_RECIVE_MSG_TYPE.PLC_SWITCH, "value": True})
            # 向PLC发送：开启检测位电机使能
            self._plc_service.send_child_message({"type": PLC_RECIVE_MSG_TYPE.DJ_ENABLE, "enable": 1})

            # 发送UI更新信号：开始检测
            self.ui_update.emit({"type": EnableUpdateSignal.START_DETECT})
            # 启动检测服务监听
            self._detect_service.start_listener()
            # 初始化结果保存服务（传入当前产品编码）
            self._save_service.recive_message(DetectResult(value=self.code.data))

            # 更新检测状态
            self._is_detecting = True
            if not auto:
                self._is_detecting_cache = True  # 缓存手动启动状态

        # 未选择产品时提示
        elif not auto:
            self.emit_info("请选择或者新建产品模板!")

    def stop_detect(self, auto=False):
        """
        停止检测流程
        :param auto: 是否为自动停止（断连后）
        """
        if self._is_detecting:
            # 向PLC发送：关闭信号接收
            self._plc_service.send_child_message({"type": PLC_RECIVE_MSG_TYPE.PLC_SWITCH, "value": False})
            # 向PLC发送：关闭检测位电机使能
            self._plc_service.send_child_message({"type": PLC_RECIVE_MSG_TYPE.DJ_ENABLE, "enable": 0})

            # 停止相机采集（已注释，禁用相机功能）
            # self._camera_service.stop_grab()

            # 发送UI更新信号：停止检测
            self.ui_update.emit({"type": EnableUpdateSignal.STOP_DETECT})
            # 停止检测服务监听
            self._detect_service.stop_listener()

            # 更新检测状态
            self._is_detecting = False
            if not auto:
                self._is_detecting_cache = False  # 清空手动启动缓存

            # 更新数据库检测计数
            DBService.update_detect_num(self.product_id, self.total.data, self.ng_nums.data, self.hd_num, self.jd_num,
                                        self.gtkh_num, self.slbz_num, self.bm_num, self.dl_num, self.jh_num,
                                        self.zz_num)
            logger.info(f"检测总数 {self.total.data}")

    def switch_product(self, product_id):
        """
        切换当前激活产品
        :param product_id: 目标产品ID
        """
        # 更新数据库激活产品状态
        DBService.change_active_product(product_id)
        # 向PLC发送重置信号
        self._plc_service.send_child_message({"type": PLC_RECIVE_MSG_TYPE.PLC_RESET})
        # 重新加载产品列表（更新标记为当前产品ID）
        self.load_product_list(update=product_id == self.product_id)

    def reload_product(self):
        """重新加载当前产品的检测参数"""
        # 同步检测参数到检测服务
        self._detect_service.recive_message(
            {
                "type": DETECTMSG.DETECT_PARAMS,
                "detect_param": self._current_product_config,
                # 分辨率参数（暂注释，使用默认值）
                # "resolution": self._config_service.get_lateral_resolution(self._current_product_config.length),
            }
        )

    def reset(self, product_id) -> None:
        """
        重置产品检测计数
        :param product_id: 目标产品ID
        """
        # 数据库重置计数为0
        DBService.update_detect_num(product_id, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)

        # 若重置当前产品，更新内存中的计数
        if product_id == self.product_id:
            self.total.data = 0
            self.ng_nums.data = 0
            # 重置所有不良品分类计数
            self.hd_num, self.jd_num, self.gtkh_num, self.slbz_num, self.bm_num, self.dl_num, self.jh_num, self.zz_num, self.hfbx_num, self.gw_num = 0, 0, 0, 0, 0, 0, 0, 0, 0, 0

        # 打印重置日志
        logger.info(f">>>>重置成功 {product_id}")

    def delete(self, product_id):
        """
        删除指定产品
        :param product_id: 目标产品ID
        """
        # 查询目标产品
        query: Product = Product.get(Product.id == product_id)
        # 从数据库删除产品
        query.delete_instance()

        # 若删除的是当前产品，自动激活最后一个产品（最大ID）
        if product_id == self.product_id:
            try:
                Product.update(state=1).where(Product.id == Product.select(fn.MAX(Product.id))).execute()
            except Exception as e:
                print(e)

        # 删除产品模板图片（忽略不存在的文件）
        Path(query.template).unlink(missing_ok=True)

        # 删除Anomalib模型文件（暂注释）
        # shutil.rmtree(rf"{SYS_ANOMALIB_MODEL_FOLDER}\{product_id}", ignore_errors=True)

        # 重新加载产品列表
        self.load_product_list()
        logger.info(f">>>>删除产品：{query.name}--{query.code} 成功")

    def plc_stateChanged(self, slot):
        """
        绑定PLC状态变更信号
        :param slot: 回调函数
        """
        self._plc_service.plc_state_update.connect(slot)

    def detect_resultChanged(self, slot):
        """
        绑定检测结果变更信号
        :param slot: 回调函数
        """
        self._detect_service.ui_update.connect(slot)

    def detect_grabChanged(self, slot):
        """
        绑定相机采集帧变更信号（已注释，禁用相机功能）
        :param slot: 回调函数
        """
        # self._camera_service.grab_detect.connect(slot)
        pass

    def device_exception(self, slot):
        """
        绑定设备异常信号（已注释，禁用相机异常监听）
        :param slot: 回调函数
        """
        # self._camera_service.device_error.connect(slot)
        pass

    def start_warning(self):
        """启动设备报警"""
        self._plc_service.send_child_message({"type": PLC_RECIVE_MSG_TYPE.DEVICE_WARNING, "value": True})

    def stop_warning(self):
        """停止设备报警"""
        self._plc_service.send_child_message({"type": PLC_RECIVE_MSG_TYPE.DEVICE_WARNING, "value": False})

    def save_result(self, data: DetectResult):
        """
        处理并保存检测结果
        :param data: 检测结果对象
        """
        # 空管不计入检测总数（result=-1表示空管）
        if data.result != -1:
            self.total.data += 1

        # 检测结果>0表示不良品，更新不良品计数
        if data.result > 0:
            self.ng_nums.data += 1
            # 累加各类不良品数量
            self.hd_num, self.jd_num, self.gtkh_num, _, self.slbz_num, self.bm_num, self.dl_num, self.jh_num, self.zz_num, self.hfbx_num, self.gw_num = np.add(
                (self.hd_num, self.jd_num, self.gtkh_num, 0, self.slbz_num, self.bm_num, self.dl_num, self.jh_num,
                 self.zz_num, self.hfbx_num, self.gw_num), data.nums
            )

        # 保存不良品结果 或 开启"保存良品"时保存良品结果
        if data.result > 0 or (data.result == 0 and self._config_service.save_ok):
            self._save_service.recive_message(data)

    def destory(self):
        """销毁视图模型：停止检测、断开信号连接"""
        self.stop_detect()  # 停止检测流程
        self.image_updated.disconnect()  # 断开图像更新信号
        self.produsts_updated.disconnect()  # 断开产品列表更新信号
