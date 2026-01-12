from ctypes import WINFUNCTYPE, byref, c_ubyte, c_void_p, cdll
from pathlib import Path
import threading

from PySide6.QtCore import QObject, Signal, Slot
import cv2

import numpy as np

from core.workers.detect_worker import DETECTMSG
from core.workers.plc_worker import PLC_RECIVE_MSG_TYPE
from db.product_config import CameraConfig
from devices.camarea.CamOperation_class import CameraOperation
from devices.camarea.CameraParams_header import (
    MV_CC_DEVICE_INFO,
    MV_CC_DEVICE_INFO_LIST,
    MV_FRAME_OUT_INFO_EX,
    MV_GENTL_DEV_INFO,
    MV_GENTL_DEV_INFO_LIST,
    MV_GENTL_IF_INFO_LIST,
    MV_GIGE_DEVICE,
    POINTER,
    cast,
)
from devices.camarea.MvCameraControl_class import MvCamera
from devices.camarea.MvErrorDefine_const import MV_OK
from utils.util import ToHexStr
import utils.my_log as myLog
from loguru import logger

winfun_ctype = WINFUNCTYPE

stFrameInfo = POINTER(MV_FRAME_OUT_INFO_EX)
pData = POINTER(c_ubyte)
FrameInfoCallBack = winfun_ctype(None, pData, stFrameInfo, c_void_p)


class CameraService(QObject):
    # 定义信号（数据变更时触发）
    grab_detect = Signal(dict)
    grab_config = Signal(dict)
    device_error = Signal(dict)
    progress_updated = Signal(str)

    def __init__(self, camera_name="MV-CL042-91GC", perfix: int = 0):
        super().__init__()
        myLog.info(f"#{perfix}相机服务初始化...")
        self.cam_name = camera_name
        self.perfix = perfix
        self.camera: CameraOperation = None
        self.img_index = 0
        self.CALL_BACK_FOR_DETECT = None
        self.detect_fun = None
        self.CALL_BACK_FOR_CONFIG = None
        self.CALL_BACK_FOR_EXCEPTION = None

        # self.imgs = self._image_mock()  # debug only

    def destory(self):
        if self.camera is not None:
            self.camera.Close_device()
            self.camera = None
            self.CALL_BACK_FOR_DETECT = None
            self.CALL_BACK_FOR_CONFIG = None
            self.CALL_BACK_FOR_EXCEPTION = None
            self.grab_detect.disconnect()
            self.grab_config.disconnect()
            self.device_error.disconnect()
            self.progress_updated.disconnect()

    def load_device(self):
        if self.camera is not None and self.camera.b_open_device:
            return True, f"#{self.perfix}相机已经打开"

        self.progress_updated.emit("正在查找相机设备...")
        ok, msg_list = self._enum_interfaces()
        # 查找相机 需要上异步操作
        ok, msg_dev = self._enum_devices(msg_list)
        if not ok:
            return False, msg_dev
        self.progress_updated.emit("正在加载相机设备...")
        # 启动相机
        self.camera = CameraOperation(msg_dev)
        ret = self.camera.Open_device()
        if 0 != ret:
            strError = "相机开启失败:" + ToHexStr(ret)
            return False, strError
        self.register_callback_for_exception()
        return True, "相机开启成功"

    # ch:枚举采集卡 | en:enum interfaces
    def _enum_interfaces(self):
        interfaceList = MV_GENTL_IF_INFO_LIST()
        ret = MvCamera.MV_CC_EnumInterfacesByGenTL(interfaceList, str(Path("devices\camarea\mvcdll\MvFGProducerCML.cti")))
        if ret != 0:
            logger.error("采集卡枚举失败! ret = :" + ToHexStr(ret))
            return False, None
        if interfaceList.nInterfaceNum == 0:
            logger.error("未发现采集卡")
            return False, None
        logger.debug("发现 %d interfaces!" % interfaceList.nInterfaceNum)
        return True, interfaceList

    def _enum_devices(self, interfaceList):
        if interfaceList is None:
            deviceList = MV_CC_DEVICE_INFO_LIST()
            ret = MvCamera.MV_CC_EnumDevices(MV_GIGE_DEVICE, deviceList)
        else:
            deviceList = MV_GENTL_DEV_INFO_LIST()
            ret = MvCamera.MV_CC_EnumDevicesByGenTL(interfaceList.pIFInfo[0], deviceList)
        if ret != 0:
            strError = "相机枚举失败! ret = :" + ToHexStr(ret)
            return False, strError

        if deviceList.nDeviceNum == 0:
            return False, "未发现相机"

        myLog.debug("发现 %d 个相机!" % deviceList.nDeviceNum)

        if interfaceList is None:
            for i in range(0, deviceList.nDeviceNum):
                mvcc_dev_info = cast(deviceList.pDeviceInfo[i], POINTER(MV_CC_DEVICE_INFO)).contents
                if mvcc_dev_info.nTLayerType == MV_GIGE_DEVICE:

                    chModelName = ""
                    for per in mvcc_dev_info.SpecialInfo.stGigEInfo.chModelName:
                        if 0 == per:
                            break
                        chModelName = chModelName + chr(per)

                    if chModelName == self.cam_name:
                        nip1 = (mvcc_dev_info.SpecialInfo.stGigEInfo.nCurrentIp & 0xFF000000) >> 24
                        nip2 = (mvcc_dev_info.SpecialInfo.stGigEInfo.nCurrentIp & 0x00FF0000) >> 16
                        nip3 = (mvcc_dev_info.SpecialInfo.stGigEInfo.nCurrentIp & 0x0000FF00) >> 8
                        nip4 = mvcc_dev_info.SpecialInfo.stGigEInfo.nCurrentIp & 0x000000FF
                        myLog.debug("%s [%d.%d.%d.%d]\n" % (chModelName, nip1, nip2, nip3, nip4))
                        device = cast(deviceList.pDeviceInfo[i], POINTER(MV_CC_DEVICE_INFO)).contents
                        return True, device
        else:
            for i in range(0, deviceList.nDeviceNum):
                device = cast(deviceList.pDeviceInfo[i], POINTER(MV_GENTL_DEV_INFO)).contents
                return True, device
        return False, f"未发现【{self.cam_name}】相机"

    def register_callback_for_detect(self):
        self.CALL_BACK_FOR_DETECT = FrameInfoCallBack(self._detect_image_callback)
        self.camera.Register_image_callBack(self.CALL_BACK_FOR_DETECT)

    def register_callback_for_config(self):
        self.img_index = 0
        self.CALL_BACK_FOR_CONFIG = FrameInfoCallBack(self._config_image_callback)
        self.camera.Register_image_callBack(self.CALL_BACK_FOR_CONFIG)

    def register_callback_for_exception(self):
        self.CALL_BACK_FOR_EXCEPTION = FrameInfoCallBack(self._exception_callback)
        self.camera.Register_exception_callBack(self.CALL_BACK_FOR_EXCEPTION)

    def _detect_image_callback(self, pData, pFrameInfo, pUser):
        """
        检测用
        :param pData:
        :param pFrameInfo:
        :param pUser:
        :return:
        """

        stFrameInfo = cast(pFrameInfo, POINTER(MV_FRAME_OUT_INFO_EX)).contents
        img_buff = None
        if stFrameInfo:
            myLog.debug(f"#{self.perfix}取图成功 {self.img_index}")

            buf_save_image = (c_ubyte * stFrameInfo.nFrameLen)()

            cdll.msvcrt.memcpy(byref(buf_save_image), pData, stFrameInfo.nFrameLen)

            img_buff = np.frombuffer(buf_save_image, count=int(stFrameInfo.nHeight * stFrameInfo.nWidth * 3), dtype=np.uint8)
            img_buff = img_buff.reshape(stFrameInfo.nHeight, stFrameInfo.nWidth, 3)

            # logger.debug(f"取图成功==\t{_image_index}")
            # img_buff = self.imgs[self.img_index % len(self.imgs)]  # debug only

            self.grab_detect.emit({"type": DETECTMSG.START_DETECT, "image_buff": img_buff, "image_index": self.img_index})

    def _config_image_callback(self, pData, pFrameInfo, pUser):
        """
        配置用
        :param pData:
        :param pFrameInfo:
        :param pUser:
        :return:
        """

        stFrameInfo = cast(pFrameInfo, POINTER(MV_FRAME_OUT_INFO_EX)).contents
        img_buff = None
        if stFrameInfo:
            myLog.debug(f"#{self.perfix}配置取图成功\t{self.img_index}")

            buf_save_image = (c_ubyte * stFrameInfo.nFrameLen)()

            cdll.msvcrt.memcpy(byref(buf_save_image), pData, stFrameInfo.nFrameLen)

            img_buff = np.frombuffer(buf_save_image, count=int(stFrameInfo.nHeight * stFrameInfo.nWidth * 3), dtype=np.uint8)
            img_buff = img_buff.reshape(stFrameInfo.nHeight, stFrameInfo.nWidth, 3)

            # img_buff = self.imgs[self.img_index % len(self.imgs)]  # debug only

            self.grab_config.emit({"image_buff": img_buff})
            self.img_index += 1

    def _exception_callback(self, nMsg, nMsgType, pUser):
        """
        配置用
        :param pData:
        :param pFrameInfo:
        :param pUser:
        :return:
        """
        logger.error(f"相机异常")
        self.camera = None
        self.device_error.emit({"type": PLC_RECIVE_MSG_TYPE.DEVICE_WARNING, "value": False})

    def start_grab_with_callback(self, is_detect=True):
        ret, msg = self.load_device()  # 断线重连
        if not ret:
            myLog.error(msg)
            return False

        if is_detect:
            self.register_callback_for_detect()
        else:
            self.register_callback_for_config()

        ret = self.camera.Start_grabbing()
        return ret == MV_OK

    def start_grab(self):
        if self.camera is not None:
            ret = self.camera.Start_grabbing()
            return ret == MV_OK
        return False

    def stop_grab(self):
        if self.camera is not None:
            ret = self.camera.Stop_grabbing()
            return ret == MV_OK
        return True

    @Slot(int)
    def trigger(self, index):
        if self.camera is not None:
            self.img_index = index
            self.camera.Trigger_once()

    def is_grabbing(self):
        return self.camera is not None and self.camera.b_start_grabbing

    def change_camera_config(self, config: CameraConfig):
        if config.line_rate_enable:
            self.camera.Set_acquisitionLineRateEnable(True)
            self.camera.Set_acquisitionLineRate(int(config.line_rate))
        else:
            self.camera.Set_acquisitionLineRateEnable(False)
        self.camera.Set_width(int(config.width))
        self.camera.Set_height(int(config.height))
        self.camera.Set_exposureTime(float(config.exposure_time))
        self.camera.Set_offsetX(int(config.horizontal_offset))
        self.camera.Set_gammaEnable(config.gamma_enable)
        self.camera.Set_reverseScanDirection(config.reverse_scan)

    def _image_mock(self):
        paths = list(Path(r"E:\yjlg\MOCK\ori").glob("*.jpg"))
        imgs = []
        for p in paths:
            imgs.append(cv2.imread(str(p)))
        return imgs


class CameraServiceSingleton:
    """相机服务单例类"""

    _instance_lock = threading.Lock()
    _instance = None
    _initialized = False

    # 保留对CameraService的引用
    _camera_service: CameraService = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            with cls._instance_lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._camera_service = CameraService()
                    cls._initialized = True
        return cls._instance

    @property
    def service(self):
        """获取Service实例"""
        if not self._initialized:
            raise RuntimeError("CameraServiceSingleton not initialized")
        return self._camera_service

    @classmethod
    def reset_instance(cls):
        """重置单例（主要用于测试）"""
        with cls._instance_lock:
            cls._instance = None
            cls._camera_service = None
            cls._initialized = False

    @classmethod
    def destory(cls):
        """销毁单例（主要用于测试）"""
        with cls._instance_lock:
            if cls._camera_service is not None:
                cls._camera_service.destory()
            cls._instance = None
            cls._camera_service = None
            cls._initialized = False
