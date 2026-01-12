from enum import Enum
from multiprocessing.connection import Connection
import socket
from threading import Lock, Thread
from multiprocessing import Process, Queue
import time
import traceback

import utils.my_log as myLog

from core.services.db_service import DBService
from utils.util import sleep_ms


# socket.setdefaulttimeout(1)


class PLC_RECIVE_MSG_TYPE(Enum):
    PLC_SWITCH = b"\x00"
    PLC_RESET = b"\x01"
    DEVICE_WARNING = b"\x02"
    CQ_PARAM = b"\x03"
    CQ_VERIFY = b"\x04"
    DJ_ENABLE = b"\x05"
    QG_ENABLE = b"\x06"


class PLC_SEND_MSGT_YPE(Enum):
    PLC_STATE = b"\x00"
    PLC_SIGNAL = b"\x01"


class PLCWorker(Process):
    """
    PLC通信进程
    1、接收PLC发来的数据（取图信号）
    2、接收主进程发来的数据（定位）,发送给PLC
    """

    def __init__(self, recive_queue: Queue, send_pipe: Connection):
        super(PLCWorker, self).__init__()
        self.daemon = True
        self._going = True
        self.recive_queue = recive_queue  # 消息队列
        self.send_pipe = send_pipe  # PLC进程与主进程通信管道
        self.pickQue = []  # 分拣信号槽
        self.cap_pickQue = {}  # 上盖信号槽
        self.pickIndex = 0  # 分拣信号索引
        self.host = None  # TCP host
        self.port = None  # TCP port
        self.sort_num = 2  # 分拣工位
        self.delay = 0  # 分拣延迟
        self.cap_num = 2  # 上盖工位
        self.cq_time = 310  # 吹气时长
        self.cq_delay = 260  # 吹气延迟
        self.record = 0  # 记录是否连续检错
        self.warn_max = 10  # 最大连续检错告警
        self.client_socket = None  # TCP实例
        self.TCP_status = False  # 连接状态：False 未连接 True 已连接
        self.switch = False  # 开关
        self.device_waring_flg = False  # 告警开关
        self.warning_thread = None
        self.t = time.time()  # 分拣信号计时

        # 配置
        self.max_retries = 4  # 最大重试次数

    def run(self):
        myLog.info("PLC服务初始化...")

        self.lock = Lock()

        self._init_config()
        self._connectASync()
        self.work()

    def _init_config(self):
        query = DBService().get_tcp_info()
        self.host = query.host
        self.port = query.port
        self.sort_num = query.sort_num
        self.delay = query.sort_delay

    def work(self):
        myLog.info("开启消息监听")
        retry_count = 0
        while self._going:
            try:
                # 接收服务器发来的数据
                response = self.client_socket.recv(8)
                if not response:
                    raise Exception("PLC断开连接")
                if self.switch:
                    retry_count = 0
                    end = time.time()
                    distance = round(end - self.t, 2)
                    myLog.debug(f"传递信号\t{self.pickIndex}\t{distance}")
                    self.t = end

                    # 信号检测小于0.3s视为无效信号
                    if distance < 0.3:
                        continue
                    # 信号检测大于1s判定为开机,不发送检测信号
                    if distance < 2:
                        self.send_pipe.send({"type": PLC_SEND_MSGT_YPE.PLC_SIGNAL, "index": self.pickIndex})

                self.sendMsg()

                # 新增接受分拣信号的信号槽
                self.cap_pickQue.update({self.pickIndex: b"\x00"})
                self.pickIndex += 1

            except socket.timeout:
                if retry_count > self.max_retries:
                    if self._reconnect():
                        retry_count = 0
                else:
                    retry_count += 1
            except Exception as e:
                # myLog.warning(f"PLC接受消息异常:{e}")
                # 连续异常5次视作链接异常，重新链接
                if retry_count > self.max_retries:
                    if self._reconnect():
                        retry_count = 0
                else:
                    retry_count += 1
        # myLog.debug('关闭消息监听...')

    def _reconnect(self):
        try:
            self.client_socket.send(b"\x02")
        except Exception as e:
            self._updateState(False)
            return self._connect_plc()
        return True

    def _connect_plc(self):
        try:
            # 创建 socket 对象
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            # self.client_socket.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
            self.client_socket.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)  # 禁用Nagle算法
            self.client_socket.settimeout(3)
            self.client_socket.connect((self.host, self.port))
            self._updateState(True)

            self._reset()
            myLog.info(f"已链接PLC {self.host}:{self.port}")

            return True
        except Exception as e:
            myLog.error(f"链接PLC异常 {self.host}:{self.port}")
        return False

    def _reset(self):
        # 重连后清空消息
        while not self.recive_queue.empty():
            self.recive_queue.get()
        self.pickQue.clear()
        self.cap_pickQue.clear()

    def _connectASync(self):
        self._connect_plc()
        # 启动命令监听线程
        command_thread = Thread(target=self._command_listener, daemon=True)
        command_thread.start()
        command_thread = Thread(target=self._sendMsg, daemon=True)
        command_thread.start()

    def _disconnect(self):
        if self.TCP_status:
            self.client_socket.close()
        self._updateState(False)
        myLog.info("停止PLC通信服务...")

    def _updateState(self, state):
        self.TCP_status = state
        self.send_pipe.send({"type": PLC_SEND_MSGT_YPE.PLC_STATE, "value": state})

    def _command_listener(self):
        """监听主进程指令"""
        while True:
            try:
                data = self.send_pipe.recv()
                cmd_type = data.get("type")
                if cmd_type == PLC_RECIVE_MSG_TYPE.PLC_SWITCH:
                    is_start = data.get("value", False)
                    if is_start:
                        while not self.recive_queue.empty():
                            self.recive_queue.get()
                    self.switch = is_start
                elif cmd_type == PLC_RECIVE_MSG_TYPE.PLC_RESET:
                    self._reset()
                elif cmd_type == PLC_RECIVE_MSG_TYPE.DEVICE_WARNING:
                    new_status = data.get("value", False)
                    with self.lock:
                        if self.device_waring_flg != new_status:
                            self.device_waring_flg = new_status
                            if new_status:
                                # 如果线程不存在或已经结束，则创建新线程
                                if self.warning_thread is None or not self.warning_thread.is_alive():
                                    self.warning_thread = Thread(target=self._device_warning, daemon=True)
                                    self.warning_thread.start()
                            else:
                                # 停止警告时可以添加清理逻辑
                                pass
                elif cmd_type == PLC_RECIVE_MSG_TYPE.CQ_PARAM:  # 吹气控制
                    self.cq_time = data.get("cq_time") // 10
                    self.cq_delay = data.get("cq_delay") // 10
                    self.client_socket.send(bytes([6, self.cq_delay, self.cq_time]))
                elif cmd_type == PLC_RECIVE_MSG_TYPE.DJ_ENABLE:  # 电机使能
                    enable = data.get("enable")
                    self.client_socket.send(bytes([7, enable]))
                elif cmd_type == PLC_RECIVE_MSG_TYPE.QG_ENABLE:  # 气缸使能
                    enable = data.get("enable")
                    self.client_socket.send(bytes([8, enable]))
                elif cmd_type == PLC_RECIVE_MSG_TYPE.CQ_VERIFY:
                    cq_time = data.get("cq_time") // 10
                    cq_delay = data.get("cq_delay") // 10
                    self.client_socket.send(bytes([6, cq_delay, cq_time]))
                    time.sleep(0.05)  # 50ms延迟
                    self.client_socket.send(b"\x01" + b"\x01" + b"\x01")
            except Exception as e:
                myLog.error(f"PLC命令监听异常", exc_info=e)
                break

    def _device_warning(self):
        protocol_header = b"\x02"
        _GJD = b"\x02"
        _FMQ = b"\x01"
        while self.device_waring_flg:
            try:
                self.client_socket.send(protocol_header + _GJD + _FMQ)
                myLog.debug(f"设备异常:{protocol_header + _GJD + _FMQ}")
                time.sleep(1)
            except Exception as e:
                pass

    def _sendMsg(self):
        while True:
            try:
                msg = self.recive_queue.get()
                index = msg.get("index")
                code = msg.get("msg")
                solt_code = self.cap_pickQue.get(index)
                if solt_code:
                    self.cap_pickQue.update({index: code})
                else:
                    myLog.error(f"msg:{msg} 检测超时")
            except Exception as e:
                myLog.error(f"PLC发送消息异常 {e}")

    def sendMsg(self):
        try:
            _GJD = b"\x00"  # 告警灯 1：黄灯,2：红灯
            _FMQ = b"\x00"  # 蜂鸣器 0:不响,1：响
            pl = len(self.cap_pickQue)
            if pl > 0 and pl >= self.cap_num:  # 仅当消息队列长度大于延迟工位数时，取值
                keys = list(self.cap_pickQue.keys())
                sleep_ms(self.delay)
                keys.sort()
                key = keys[0]  # 升序排序，获取最小key
                code = self.cap_pickQue.get(key)
                self.pickQue.append(code)
                sort_code = b"\x00"
                if len(self.pickQue) > self.sort_num - self.cap_num:
                    sort_code = self.pickQue.pop(0)
                    if sort_code == b"\x01":
                        self.record = 3  # 连续计数区间，即连续3个中存在NG则连续告警+1
                        self.defect_num += 1
                        # 超过设定阈值的5倍时红灯蜂鸣器告警
                        if self.defect_num >= self.warn_max * 5:
                            _GJD = b"\x02"
                            _FMQ = b"\x01"
                            self.warn_info = "发现连续检测错误，请确认设备工序是否异常！"
                            myLog.error(f"连续检出错误，请确认印刷设备是否异常")
                        elif self.defect_num >= self.warn_max:
                            _GJD = b"\x01"
                            self.warn_info = "发现连续检测错误，请确认设备工序是否异常！"
                            myLog.warning(f"连续检出错误，请确认印刷设备是否异常")
                        myLog.debug(f"发送分拣信号\t{key}:{sort_code + _GJD + _FMQ + code}\t{len(self.cap_pickQue) - 1}\t{round(time.time() - self.t, 2)}")
                try:
                    self.client_socket.send(sort_code + _GJD + _FMQ + code)
                    # myLog.debug(f"发送分拣信号\t{key}:{sort_code + _GJD + _FMQ + code}\t{len(self.cap_pickQue) - 1}\t{round(time.time() - self.t, 2)}")
                    self.t = time.time()
                except Exception as e:
                    traceback.print_exc()
                    myLog.error(f"发送分拣信号失败:f{key}, {sort_code + _GJD + _FMQ + code}")
                # elif code == b"\x02":
                #     _GJD = b"\x02"
                #     _FMQ = b"\x01"
                #     try:
                #         self.client_socket.send(code + _GJD + _FMQ)
                #         myLog.debug(f"发送分拣信号\t{key}:{code + _GJD + _FMQ}\t{len(self.pickQue) - 1}\t{round(time.time() - self.t, 2)}")
                #         self.t = time.time()
                #     except Exception as e:
                #         traceback.print_exc()
                #         myLog.error(f"发送分拣信号失败:f{key}, {code + _GJD + _FMQ}")
                else:
                    self.record = max(0, self.record - 1)
                    if self.record == 0:
                        self.defect_num = 0  # 重置连续检测错误数
                    self.warn_info = ""
                self.cap_pickQue.pop(key)
        except Exception as e:
            myLog.error(f"分拣异常，分拣队列长度：{len(self.cap_pickQue)}", exc_info=e)

    def terminate(self) -> None:
        self._going = False
        self._disconnect()
        if self.is_alive():
            super().terminate()
