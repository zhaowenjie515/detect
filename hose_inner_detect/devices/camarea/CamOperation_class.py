# -- coding: utf-8 --
import utils.my_log as myLog

from devices.camarea.CameraParams_header import *
from devices.camarea.MvCameraControl_class import *
from devices.camarea.MvErrorDefine_const import *
from devices.camarea.PixelType_header import *


# 转为16进制字符串
def To_hex_str(num):
    chaDic = {10: "a", 11: "b", 12: "c", 13: "d", 14: "e", 15: "f"}
    hexStr = ""
    if num < 0:
        num = num + 2**32
    while num >= 16:
        digit = num % 16
        hexStr = chaDic.get(digit, str(digit)) + hexStr
        num //= 16
    hexStr = chaDic.get(num, str(num)) + hexStr
    return hexStr


# 是否是Mono图像
def Is_mono_data(enGvspPixelType):
    if (
        PixelType_Gvsp_Mono8 == enGvspPixelType
        or PixelType_Gvsp_Mono10 == enGvspPixelType
        or PixelType_Gvsp_Mono10_Packed == enGvspPixelType
        or PixelType_Gvsp_Mono12 == enGvspPixelType
        or PixelType_Gvsp_Mono12_Packed == enGvspPixelType
    ):
        return True
    else:
        return False


# 是否是彩色图像
def Is_color_data(enGvspPixelType):
    if (
        PixelType_Gvsp_BayerGR8 == enGvspPixelType
        or PixelType_Gvsp_BayerRG8 == enGvspPixelType
        or PixelType_Gvsp_BayerGB8 == enGvspPixelType
        or PixelType_Gvsp_BayerBG8 == enGvspPixelType
        or PixelType_Gvsp_BayerGR10 == enGvspPixelType
        or PixelType_Gvsp_BayerRG10 == enGvspPixelType
        or PixelType_Gvsp_BayerGB10 == enGvspPixelType
        or PixelType_Gvsp_BayerBG10 == enGvspPixelType
        or PixelType_Gvsp_BayerGR12 == enGvspPixelType
        or PixelType_Gvsp_BayerRG12 == enGvspPixelType
        or PixelType_Gvsp_BayerGB12 == enGvspPixelType
        or PixelType_Gvsp_BayerBG12 == enGvspPixelType
        or PixelType_Gvsp_BayerGR10_Packed == enGvspPixelType
        or PixelType_Gvsp_BayerRG10_Packed == enGvspPixelType
        or PixelType_Gvsp_BayerGB10_Packed == enGvspPixelType
        or PixelType_Gvsp_BayerBG10_Packed == enGvspPixelType
        or PixelType_Gvsp_BayerGR12_Packed == enGvspPixelType
        or PixelType_Gvsp_BayerRG12_Packed == enGvspPixelType
        or PixelType_Gvsp_BayerGB12_Packed == enGvspPixelType
        or PixelType_Gvsp_BayerBG12_Packed == enGvspPixelType
        or PixelType_Gvsp_YUV422_Packed == enGvspPixelType
        or PixelType_Gvsp_YUV422_YUYV_Packed == enGvspPixelType
    ):
        return True
    else:
        return False


PreampGain_Enum = [1000, 1400, 1600, 2400, 3200]


# 相机操作类
class CameraOperation:

    def __init__(
        self,
        st_device=None,
        camera_ip=None,
        local_host=None,
        perfix=0,
        b_open_device=False,
        b_start_grabbing=False,
        b_thread_closed=False,
        st_frame_info=None,
        b_exit=False,
        b_save_bmp=False,
        b_save_jpg=False,
        buf_save_image=None,
        n_save_image_size=0,
    ):

        self.obj_cam = None
        self.st_device = st_device
        self.st_camera_ip = camera_ip
        self.st_net_ip = local_host
        self.perfix = perfix
        self.b_open_device = b_open_device
        self.b_start_grabbing = b_start_grabbing
        self.b_thread_closed = b_thread_closed
        self.st_frame_info = st_frame_info
        self.b_exit = b_exit
        self.b_save_bmp = b_save_bmp
        self.b_save_jpg = b_save_jpg
        self.buf_grab_image = None
        self.buf_grab_image_size = 0
        self.buf_save_image = buf_save_image
        self.n_save_image_size = n_save_image_size
        self.stFrameInfo = MV_FRAME_OUT_INFO_EX()
        self.NeedBufSize = None
        self.winHandle = None

    # 打开相机
    def Open_device(self):
        if not self.b_open_device:
            # ch:选择设备并创建句柄 | en:Select device and create handle
            if self.st_device is not None:
                self.obj_cam = MvCamera()
                ret = self.obj_cam.MV_CC_CreateHandleByGenTL(self.st_device)
                if ret != 0:
                    ret = self.obj_cam.MV_CC_CreateHandle(self.st_device)
            elif self.st_camera_ip is not None and self.st_net_ip is not None:

                stDevInfo = MV_CC_DEVICE_INFO()
                stGigEDev = MV_GIGE_DEVICE_INFO()

                deviceIpList = self.st_camera_ip.split(".")
                stGigEDev.nCurrentIp = (int(deviceIpList[0]) << 24) | (int(deviceIpList[1]) << 16) | (int(deviceIpList[2]) << 8) | int(deviceIpList[3])

                netIpList = self.st_net_ip.split(".")
                stGigEDev.nNetExport = (int(netIpList[0]) << 24) | (int(netIpList[1]) << 16) | (int(netIpList[2]) << 8) | int(netIpList[3])

                stDevInfo.nTLayerType = MV_GIGE_DEVICE
                stDevInfo.SpecialInfo.stGigEInfo = stGigEDev

                self.obj_cam = MvCamera()
                ret = self.obj_cam.MV_CC_CreateHandle(stDevInfo)
            else:
                return MV_E_CALLORDER

            if ret != 0:
                self.obj_cam.MV_CC_DestroyHandle()
                return ret

            ret = self.obj_cam.MV_CC_OpenDevice()
            if ret != 0:
                return ret
            myLog.info(f"#{self.perfix}建立相机链接")
            self.b_open_device = True
            self.b_thread_closed = False

            # ch:探测网络最佳包大小(只对GigE相机有效) | en:Detection network optimal package size(It only works for the GigE camera)
            nPacketSize = self.obj_cam.MV_CC_GetOptimalPacketSize()
            if int(nPacketSize) > 0:
                ret = self.obj_cam.MV_CC_SetIntValue("GevSCPSPacketSize", nPacketSize)
                if ret != 0:
                    myLog.warning("warning: set packet size fail! ret[0x%x]" % ret)
            else:
                myLog.warning("warning: set packet size fail! ret[0x%x]" % nPacketSize)

            # self.Set_balanceWhiteAuto(2)
            # 设置相机采集模式：软触发
            self.Set_trigger_mode_frame_software()
            self.Set_pixelFormat(0x01080009)  # Bayer RB8

            # 设置取流策略
            """
               • OneByOne: 从旧到新一帧一帧的从输出缓存列表中获取图像，打开设备后默认为该策略
               • LatestImagesOnly: 仅从输出缓存列表中获取最新的一帧图像，同时清空输出缓存列表
               • LatestImages: 从输出缓存列表中获取最新的OutputQueueSize帧图像，其中OutputQueueSize范围为1 - ImageNodeNum，可用MV_CC_SetOutputQueueSize()接口设置，ImageNodeNum默认为1，可用MV_CC_SetImageNodeNum()接口设置OutputQueueSize设置成1等同于LatestImagesOnly策略，OutputQueueSize设置成ImageNodeNum等同于OneByOne策略
               • UpcomingImage: 在调用取流接口时忽略输出缓存列表中所有图像，并等待设备即将生成的一帧图像。该策略只支持GigE设备，不支持U3V设备
            """
            # ret = self.obj_cam.MV_CC_SetGrabStrategy(enGrabStrategy=MV_GrabStrategy_UpcomingImage)
            # if ret != 0:
            #     logger.error("设置取流策略失败! ret[0x%x]" % ret)
            # else:
            #     logger.info("设置取流策略为 %s" % 'UpcomingImage')

            # stOutFrame = MV_FRAME_OUT()

            stPayloadSize = MVCC_INTVALUE_EX()
            ret_temp = self.obj_cam.MV_CC_GetIntValueEx("PayloadSize", stPayloadSize)
            if ret_temp != MV_OK:
                return ret_temp
            self.NeedBufSize = int(stPayloadSize.nCurValue)
            return MV_OK

    def Register_image_callBack(self, CALL_BACK_FUN=None):
        # 注册回调取图
        ret = self.obj_cam.MV_CC_RegisterImageCallBackForBGR(CALL_BACK_FUN, None)
        if ret != 0:
            myLog.error(f"注册回调取图失败 {ret}")
            return
        myLog.debug("注册回调取图成功")

    def Register_exception_callBack(self, CALL_BACK_FUN=None):
        # 注册异常消息回调
        ret = self.obj_cam.MV_CC_RegisterExceptionCallBack(CALL_BACK_FUN, None)
        if ret != 0:
            myLog.error(f"注册异常消息回调失败 {ret}")
            return
        myLog.info("注册异常消息回调成功")

    def ClearImageBuffer(self):
        # 清除取流数据缓存
        if self.b_start_grabbing and self.b_open_device:
            ret = self.obj_cam.MV_CC_ClearImageBuffer()
            if ret != 0:
                myLog.error(f"清除取流数据缓存失败 {ret}")
                return
            myLog.debug("清除取流数据缓存成功")

    # 抓图模式
    def Start_grabbing(self):
        if not self.b_start_grabbing and self.b_open_device:
            self.b_exit = False
            ret = self.obj_cam.MV_CC_StartGrabbing()
            if ret != 0:
                return ret
            self.b_start_grabbing = True
            self.ClearImageBuffer()
            myLog.info(f"#{self.perfix}开始取流")
            return MV_OK
        return MV_E_CALLORDER

    # 停止取图
    def Stop_grabbing(self):
        if self.b_start_grabbing and self.b_open_device:
            # 退出线程
            if self.b_thread_closed:
                self.b_thread_closed = False
            ret = self.obj_cam.MV_CC_StopGrabbing()
            if ret != 0:
                return ret
            self.b_start_grabbing = False
            self.b_exit = True
            self.buf_save_image = None
            myLog.info(f"#{self.perfix}停止取流...")
            return MV_OK
        else:
            return MV_E_CALLORDER

    # 关闭相机
    def Close_device(self):
        if self.b_open_device:
            # 退出线程
            if self.b_thread_closed:
                self.b_thread_closed = False
            ret = self.obj_cam.MV_CC_CloseDevice()
            if ret != 0:
                return ret

        # ch:销毁句柄 | Destroy handle
        self.obj_cam.MV_CC_DestroyHandle()
        self.b_open_device = False
        self.b_start_grabbing = False
        self.b_exit = True
        myLog.info(f"#{self.perfix}断开相机链接...")

        return MV_OK

    # 设置触发模式
    def Set_trigger_mode(self, is_trigger_mode):
        if not self.b_open_device:
            return MV_E_CALLORDER

        self.obj_cam.MV_CC_SetEnumValue("TriggerSelector", 6)
        self.obj_cam.MV_CC_SetEnumValue("TriggerActivation", 0)
        if not is_trigger_mode:
            ret = self.obj_cam.MV_CC_SetEnumValue("TriggerMode", MV_TRIGGER_MODE_OFF)
            if ret != 0:
                return ret
            myLog.debug("设置触发模式为 内触发")

            # ch:设置采集模式为连续 | en:Set acquisition mode as continuous
            ret = self.obj_cam.MV_CC_SetEnumValue("AcquisitionMode", MV_ACQ_MODE_CONTINUOUS)
            if ret != 0:
                myLog.error("设置采集模式失败! ret[0x%x]" % ret)
                return
            myLog.debug("设置采集模式为 连续")
        else:
            ret = self.obj_cam.MV_CC_SetEnumValue("TriggerMode", MV_TRIGGER_MODE_ON)
            if ret != 0:
                return ret
            myLog.debug("设置触发模式为 外触发")
            ret = self.obj_cam.MV_CC_SetEnumValue("TriggerSource", MV_TRIGGER_SOURCE_SOFTWARE)
            if ret != 0:
                return ret
            myLog.debug("设置触发源为 软触发")

        return MV_OK

    def Set_trigger_mode_frame_line(self):
        """
        行 + 帧触发
        编码器源A:Line3
        编码器源B:Line1
        变频器:编码器模块输出
        开启半帧输出
        开启丢行使能
        """
        # 打开帧触发
        self._Set_trigger_mode_frame()
        # 打开行触发
        self._Set_trigger_mode_line()
        # 设置半帧输出
        self.Set_partialImageOutputMode()
        # 丢行使能
        self.Set_abnormalLineEnable(1)
        # 设置编码器
        self.Set_Encoder()
        # 设置变频器
        self.Set_inputSource()

        return MV_OK

    def Set_trigger_mode_frame_software(self, mode=True):
        """帧触发模式（软）"""
        self.obj_cam.MV_CC_SetEnumValue("TriggerSelector", 9)
        self.obj_cam.MV_CC_SetEnumValue("TriggerMode", MV_TRIGGER_MODE_OFF)
        self.Set_trigger_mode(mode)

    def Set_trigger_mode_frame_line0(self):
        """帧触发模式（信号）"""
        self.obj_cam.MV_CC_SetEnumValue("TriggerSelector", 9)
        self.obj_cam.MV_CC_SetEnumValue("TriggerMode", MV_TRIGGER_MODE_OFF)
        self._Set_trigger_mode_frame()

    def _Set_trigger_mode_frame(self):
        if not self.b_open_device:
            return MV_E_CALLORDER

        ret = self.obj_cam.MV_CC_SetEnumValue("TriggerSelector", 6)
        if ret != 0:
            return ret
        myLog.debug("设置触发器选择器为 帧触发")

        ret = self.obj_cam.MV_CC_SetEnumValue("TriggerMode", MV_TRIGGER_MODE_ON)
        if ret != 0:
            return ret
        myLog.debug("设置触发模式为 外触发")

        ret = self.obj_cam.MV_CC_SetEnumValue("TriggerSource", MV_TRIGGER_SOURCE_LINE0)
        if ret != 0:
            return ret
        myLog.debug("设置触发源为 线路0")

        ret = self.obj_cam.MV_CC_SetEnumValue("TriggerActivation", 3)
        if ret != 0:
            return ret
        myLog.debug("设置触发极性为 低电平")

    def Set_trigger_mode_line(self):
        """
        行触发模式
        编码器源A:Line3
        编码器源B:Line1
        变频器:编码器模块输出
        开启阵超时,超时时间1000ms
        开启半帧输出
        开启丢行使能
        """
        self.obj_cam.MV_CC_SetEnumValue("TriggerSelector", 6)
        self.obj_cam.MV_CC_SetEnumValue("TriggerMode", MV_TRIGGER_MODE_OFF)
        self._Set_trigger_mode_line()
        self.Set_frameTimeoutEnable(True)
        self.Set_frameTimeoutTime(1000)
        self.Set_partialImageOutputMode()
        self.Set_abnormalLineEnable(1)
        self.Set_Encoder()
        self.Set_inputSource()

    def _Set_trigger_mode_line(self):
        if not self.b_open_device:
            return MV_E_CALLORDER

        ret = self.obj_cam.MV_CC_SetEnumValue("TriggerSelector", 9)
        if ret != 0:
            return ret
        myLog.debug("设置触发器选择器为 行触发")

        ret = self.obj_cam.MV_CC_SetEnumValue("TriggerMode", MV_TRIGGER_MODE_ON)
        if ret != 0:
            return ret
        myLog.debug("设置触发模式为 外触发")

        ret = self.obj_cam.MV_CC_SetEnumValue("TriggerSource", MV_TRIGGER_SOURCE_FrequencyConverter)
        if ret != 0:
            return ret
        myLog.debug("设置触发源为 变频器")

        ret = self.obj_cam.MV_CC_SetEnumValue("TriggerActivation", 0)
        if ret != 0:
            return ret
        myLog.debug("设置触发极性为 上升沿")
        return MV_OK

    # 设置图像超时输出模式
    def Set_partialImageOutputMode(self):
        if not self.b_open_device:
            return MV_E_CALLORDER

        ret = self.obj_cam.MV_CC_SetEnumValue("PartialImageOutputMode", 1)  # 半帧输出
        if ret != 0:
            return ret
        myLog.debug("设置图像超时输出模式为 半帧输出")

    # 设置帧超时启用
    def Set_frameTimeoutEnable(self, enable):
        if not self.b_open_device:
            return MV_E_CALLORDER

        ret = self.obj_cam.MV_CC_SetBoolValue("FrameTimeoutEnable", enable)  # 半帧输出
        if ret != 0:
            return ret
        myLog.debug("设置帧超时启用")

    # 设置帧超时时间（ms）
    def Set_frameTimeoutTime(self, time):
        if not self.b_open_device:
            return MV_E_CALLORDER

        ret = self.obj_cam.MV_CC_SetIntValue("FrameTimeoutTime", time)
        if ret != 0:
            return ret

        myLog.debug("设置帧超时启用")

    # 丢行功能
    def Set_abnormalLineEnable(self, enable):
        if self.b_open_device:
            ret = self.obj_cam.MV_CC_SetBoolValue("AbnormalLineEnable", enable)
            if ret != 0:
                myLog.error("set AbnormalLineEnable fail! ret = " + To_hex_str(ret))
            return ret

    def Set_Encoder(self):
        if not self.b_open_device:
            return MV_E_CALLORDER

        ret = self.obj_cam.MV_CC_SetEnumValue("EncoderSourceA", MV_TRIGGER_SOURCE_LINE3)
        if ret != 0:
            return ret
        myLog.debug("设置编码器源A为 LINE3")

        ret = self.obj_cam.MV_CC_SetEnumValue("EncoderSourceB", MV_TRIGGER_SOURCE_LINE1)
        if ret != 0:
            return ret
        myLog.debug("设置编码器源B为 LINE1")

    def Set_inputSource(self):
        if not self.b_open_device:
            return MV_E_CALLORDER

        ret = self.obj_cam.MV_CC_SetEnumValue("InputSource", 7)
        if ret != 0:
            return ret
        myLog.debug("设置输入源为 编码器模块输出")

    # 获取预分频器
    def Get_preDivider(self):
        if self.b_open_device:
            preDivider = MVCC_INTVALUE()
            memset(byref(preDivider), 0, sizeof(MVCC_INTVALUE))
            ret = self.obj_cam.MV_CC_GetIntValue("PreDivider", preDivider)
            if ret != 0:
                return ret
            return preDivider.nCurValue

    # 设置预分频器
    def Set_preDivider(self, pre: int):
        if self.b_open_device:
            ret = self.obj_cam.MV_CC_SetIntValue("PreDivider", pre)
            if ret != 0:
                myLog.error("set PreDivider fail! ret = " + To_hex_str(ret))
            return ret

    # 获取乘法器
    def Get_multiplier(self):
        if self.b_open_device:
            multiplier = MVCC_INTVALUE()
            memset(byref(multiplier), 0, sizeof(MVCC_INTVALUE))
            ret = self.obj_cam.MV_CC_GetIntValue("Multiplier", multiplier)
            if ret != 0:
                return ret
            return multiplier.nCurValue

    # 设置乘法器
    def Set_multiplier(self, pre: int):
        if self.b_open_device:
            ret = self.obj_cam.MV_CC_SetIntValue("Multiplier", pre)
            if ret != 0:
                myLog.error("set Multiplier fail! ret = " + To_hex_str(ret))
            return ret

    # 获取后分频器
    def Get_postDivider(self):
        if self.b_open_device:
            postDivider = MVCC_INTVALUE()
            memset(byref(postDivider), 0, sizeof(MVCC_INTVALUE))
            ret = self.obj_cam.MV_CC_GetIntValue("PostDivider", postDivider)
            if ret != 0:
                return ret
            return postDivider.nCurValue

    # 设置后分频器
    def Set_postDivider(self, pre: int):
        if self.b_open_device:
            ret = self.obj_cam.MV_CC_SetIntValue("PostDivider", pre)
            if ret != 0:
                myLog.error("set PostDivider fail! ret = " + To_hex_str(ret))
            return ret

    # 软触发一次
    def Trigger_once(self):
        if self.b_open_device:
            return self.obj_cam.MV_CC_SetCommandValue("TriggerSoftware")

    def Acquisition_start(self):
        if self.b_open_device:
            myLog.debug("开始采集")
            self.ClearImageBuffer()
            return self.obj_cam.MV_CC_SetCommandValue("AcquisitionStart")

    def Acquisition_stop(self):
        if self.b_open_device:
            myLog.debug("停止采集")
            self.ClearImageBuffer()
            return self.obj_cam.MV_CC_SetCommandValue("AcquisitionStop")

    # 获取理论行频
    def Get_resultingLineRate(self):
        if self.b_open_device:
            resultingLineRate = MVCC_INTVALUE()
            memset(byref(resultingLineRate), 0, sizeof(MVCC_INTVALUE))
            ret = self.obj_cam.MV_CC_GetIntValue("ResultingLineRate", resultingLineRate)
            if ret != 0:
                return ret
            # print("resultingLineRate:", resultingLineRate.nCurValue)
            return resultingLineRate.nCurValue

    # 获取理论推荐触发行频（Hz）
    def Get_resultingTriggerLineRate(self):
        if self.b_open_device:
            resultingTriggerLineRate = MVCC_INTVALUE()
            memset(byref(resultingTriggerLineRate), 0, sizeof(MVCC_INTVALUE))
            ret = self.obj_cam.MV_CC_GetIntValue("ResultingTriggerLineRate", resultingTriggerLineRate)
            if ret != 0:
                return ret
            return resultingTriggerLineRate.nCurValue

    def Get_acquisitionLineRate(self):
        if self.b_open_device:
            acquisitionLineRate = MVCC_INTVALUE()
            memset(byref(acquisitionLineRate), 0, sizeof(MVCC_INTVALUE))
            ret = self.obj_cam.MV_CC_GetIntValue("AcquisitionLineRate", acquisitionLineRate)
            if ret != 0:
                return ret
            # print("acquisitionLineRate:", acquisitionLineRate.nCurValue)
            return acquisitionLineRate.nCurValue

    # 设置行频
    def Set_acquisitionLineRate(self, rate: int):
        if self.b_open_device:
            ret = self.obj_cam.MV_CC_SetIntValue("AcquisitionLineRate", rate)
            # print("AcquisitionLineRate", rate)
            if ret != 0:
                myLog.error("set AcquisitionLineRate fail! ret = " + To_hex_str(ret))
            return ret

    # 获取行频使能
    def Get_acquisitionLineRateEnable(self):
        if self.b_open_device:
            acquisitionLineRateEnable = MVCC_ENUMVALUE()
            memset(byref(acquisitionLineRateEnable), 0, sizeof(MVCC_ENUMVALUE))
            ret = self.obj_cam.MV_CC_GetBoolValue("AcquisitionLineRateEnable", acquisitionLineRateEnable)
            if ret != 0:
                return ret
            # print("AcquisitionLineRateEnable", acquisitionLineRateEnable.nCurValue)
            return acquisitionLineRateEnable.nCurValue

    # 设置行频使能
    def Set_acquisitionLineRateEnable(self, enable: int):
        if self.b_open_device:
            ret = self.obj_cam.MV_CC_SetBoolValue("AcquisitionLineRateEnable", enable)
            # print("AcquisitionLineRateEnable", enable)
            if ret != 0:
                myLog.error("set AcquisitionLineRateEnable fail! ret = " + To_hex_str(ret))
            return ret

    # 获取伽马校正使能
    def Get_gammaEnable(self):
        if self.b_open_device:
            gammaEnable = MVCC_ENUMVALUE()
            memset(byref(gammaEnable), 0, sizeof(MVCC_ENUMVALUE))
            ret = self.obj_cam.MV_CC_GetBoolValue("GammaEnable", gammaEnable)
            if ret != 0:
                return ret
            # print("AcquisitionLineRateEnable", acquisitionLineRateEnable.nCurValue)
            return gammaEnable.nCurValue

    def Set_gammaEnable(self, enable: int):
        if self.b_open_device:
            ret = self.obj_cam.MV_CC_SetBoolValue("GammaEnable", enable)
            if ret != 0:
                myLog.error("set GammaEnable fail! ret = " + To_hex_str(ret))
            return ret

    # 获取反向扫描使能
    def Get_reverseScanDirection(self):
        if self.b_open_device:
            reverseScanDirection = MVCC_ENUMVALUE()
            memset(byref(reverseScanDirection), 0, sizeof(MVCC_ENUMVALUE))
            ret = self.obj_cam.MV_CC_GetBoolValue("ReverseScanDirection", reverseScanDirection)
            if ret != 0:
                return ret
            return reverseScanDirection.nCurValue

    def Set_reverseScanDirection(self, enable: int):
        if self.b_open_device:
            ret = self.obj_cam.MV_CC_SetBoolValue("ReverseScanDirection", enable)
            if ret != 0:
                myLog.error("set ReverseScanDirection fail! ret = " + To_hex_str(ret))
            return ret

    # 获取数字增益使能
    def Get_digitalShiftEnable(self):
        if self.b_open_device:
            digitalShiftEnable = MVCC_ENUMVALUE()
            memset(byref(digitalShiftEnable), 0, sizeof(MVCC_ENUMVALUE))
            ret = self.obj_cam.MV_CC_GetBoolValue("DigitalShiftEnable", digitalShiftEnable)
            if ret != 0:
                return ret
            return digitalShiftEnable.nCurValue

    def Set_digitalShiftEnable(self, enable: int):
        if self.b_open_device:
            ret = self.obj_cam.MV_CC_SetBoolValue("DigitalShiftEnable", enable)
            if ret != 0:
                myLog.error("set DigitalShiftEnable fail! ret = " + To_hex_str(ret))
            return ret

    # 获取数字增益
    def Get_digitalShift(self):
        if self.b_open_device:
            digitalShift = MVCC_FLOATVALUE()
            memset(byref(digitalShift), 0, sizeof(MVCC_FLOATVALUE))
            ret = self.obj_cam.MV_CC_GetFloatValue("DigitalShift", digitalShift)
            if ret != 0:
                return ret
            # print("TriggerDelay", triggerDelay.fCurValue)
            return digitalShift.fCurValue

        # 设置触发延迟

    def Set_digitalShift(self, delay: float):
        if self.b_open_device:
            ret = self.obj_cam.MV_CC_SetFloatValue("DigitalShift", delay)
            if ret != 0:
                myLog.error("set DigitalShift fail! ret = " + To_hex_str(ret))
            return ret

    # 获取前置放大增益
    def Get_preampGain(self):
        if self.b_open_device:
            gain = MVCC_ENUMVALUE()
            memset(byref(gain), 0, sizeof(MVCC_ENUMVALUE))
            ret = self.obj_cam.MV_CC_GetEnumValue("PreampGain", gain)
            if ret != 0:
                return ret
            # print("TriggerDelay", triggerDelay.fCurValue)
            return PreampGain_Enum.index(gain.nCurValue)

        # 设置触发延迟

    def Set_preampGain(self, index: int):
        if self.b_open_device:

            ret = self.obj_cam.MV_CC_SetEnumValue("PreampGain", PreampGain_Enum[index])
            if ret != 0:
                myLog.error("set PreampGain fail! ret = " + To_hex_str(ret))
            return ret

    def Set_balanceWhiteAuto(self, value: int):
        if self.b_open_device:
            ret = self.obj_cam.MV_CC_SetEnumValue("BalanceWhiteAuto", value)
            if ret != 0:
                myLog.error("set BalanceWhiteAuto fail! ret = " + To_hex_str(ret))
            return ret

    # 获取增益
    def Get_gain(self):
        if self.b_open_device:
            gain = MVCC_FLOATVALUE()
            memset(byref(gain), 0, sizeof(MVCC_FLOATVALUE))
            ret = self.obj_cam.MV_CC_GetFloatValue("Gain", gain)
            if ret != 0:
                return ret
            # print("TriggerDelay", triggerDelay.fCurValue)
            return gain.fCurValue

        # 设置触发延迟

    def Set_gain(self, delay: float):
        if self.b_open_device:
            ret = self.obj_cam.MV_CC_SetFloatValue("Gain", delay)
            if ret != 0:
                myLog.error("set Gain fail! ret = " + To_hex_str(ret))
            return ret

    # 获取触发延迟
    def Get_triggerDelay(self):
        if self.b_open_device:
            triggerDelay = MVCC_FLOATVALUE()
            memset(byref(triggerDelay), 0, sizeof(MVCC_FLOATVALUE))
            ret = self.obj_cam.MV_CC_GetFloatValue("TriggerDelay", triggerDelay)
            if ret != 0:
                return ret
            # print("TriggerDelay", triggerDelay.fCurValue)
            return triggerDelay.fCurValue

    # 设置触发延迟
    def Set_triggerDelay(self, delay: float):
        if self.b_open_device:
            ret = self.obj_cam.MV_CC_SetFloatValue("TriggerDelay", delay)
            # print("TriggerDelay", delay)
            if ret != 0:
                myLog.error("set TriggerDelay fail! ret = " + To_hex_str(ret))
            return ret

    # 获取曝光时间
    def Get_exposureTime(self):
        if self.b_open_device:
            exposureTime = MVCC_FLOATVALUE()
            memset(byref(exposureTime), 0, sizeof(MVCC_FLOATVALUE))
            ret = self.obj_cam.MV_CC_GetFloatValue("ExposureTime", exposureTime)
            if ret != 0:
                return ret
            # print("exposureTime", exposureTime.fCurValue)
            return exposureTime.fCurValue

    # 设置曝光时间
    def Set_exposureTime(self, exposure_time: float):
        if self.b_open_device:
            ret = self.obj_cam.MV_CC_SetFloatValue("ExposureTime", exposure_time)
            # print(ret, "ExposureTime", exposure_time)
            if ret != 0:
                myLog.error("set exposure time fail! ret = " + To_hex_str(ret))
            return ret

    # 获取宽度
    def Get_width(self):
        if self.b_open_device:
            width = MVCC_INTVALUE()
            memset(byref(width), 0, sizeof(MVCC_INTVALUE))
            ret = self.obj_cam.MV_CC_GetIntValue("Width", width)
            if ret != 0:
                return ret
            # print("width", width.nCurValue)
            return width.nCurValue

    # 设置宽度
    def Set_width(self, width: int):
        if self.b_open_device:
            re = width % 32
            width = width - re
            # 避免offset有偏移值，导致后续设置宽高失败
            # self.obj_cam.MV_CC_SetIntValue("OffsetX", 0)
            # self.obj_cam.MV_CC_SetIntValue("OffsetY", 0)
            ret = self.obj_cam.MV_CC_SetIntValue("Width", width)
            # print("Width", width)
            if ret != 0:
                myLog.error("set Width fail! ret = " + To_hex_str(ret))
            return ret

    # 获取宽度
    def Get_offsetX(self):
        if self.b_open_device:
            width = MVCC_INTVALUE()
            memset(byref(width), 0, sizeof(MVCC_INTVALUE))
            ret = self.obj_cam.MV_CC_GetIntValue("OffsetX", width)
            if ret != 0:
                return ret
            # print("OffsetX", width.nCurValue)
            return width.nCurValue

    # 设置宽度
    def Set_offsetX(self, offset: int):
        if self.b_open_device:
            ret = self.obj_cam.MV_CC_SetIntValue("OffsetX", offset)
            # print("OffsetX", offset)
            if ret != 0:
                myLog.error("set OffsetX fail! ret = " + To_hex_str(ret))
            return ret

    # 获取高度
    def Get_height(self):
        if self.b_open_device:
            height = MVCC_INTVALUE()
            memset(byref(height), 0, sizeof(MVCC_INTVALUE))
            ret = self.obj_cam.MV_CC_GetIntValue("Height", height)
            if ret != 0:
                return ret
            # print("height", height.nCurValue)
            return height.nCurValue

    # 设置高度
    def Set_height(self, height: int):
        if self.b_open_device:
            ret = self.obj_cam.MV_CC_SetIntValue("Height", height)
            # print("Height", height)
            if ret != 0:
                myLog.error("set Height rate fail! ret = " + To_hex_str(ret))
            return ret

    # 设置图像格式
    def Set_pixelFormat(self, value: int):
        if self.b_open_device:
            ret = self.obj_cam.MV_CC_SetEnumValue("PixelFormat", value)
            if ret != 0:
                myLog.error("set PixelFormat fail! ret = " + To_hex_str(ret))
            return ret

    # 计算行频
    def calculte_line_rate(self, width: int, height: int, speed: int):
        # todo
        """
        width 样品宽度
        height  样品直径
        speed 样品转速
        """

    # 设置数据块选择器
    def Set_chunkSelector(self):
        if self.b_open_device:
            ret = self.obj_cam.MV_CC_SetEnumValue("ChunkSelector", 1)
            if ret != 0:
                myLog.error("set ChunkSelector fail! ret = " + To_hex_str(ret))
                return ret

            ret = self.obj_cam.MV_CC_SetBoolValue("ChunkEnable", 1)
            if ret != 0:
                myLog.error("set ChunkEnable fail! ret = " + To_hex_str(ret))
            return ret
