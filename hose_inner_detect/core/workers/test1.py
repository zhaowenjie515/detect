# test1.py - 新增定时检测功能
import sys
import os
import cv2
import numpy as np
from multiprocessing import Queue, Pipe
import time
import threading  # 新增：用于定时任务
import signal  # 新增：用于优雅退出

# ========== 用户指定参数==========
AREA_THRESHOLD = 10  # 小面积缺陷过滤阈值：面积小于该值的缺陷不计入统计
INCLUDE_BAIXIAN = True  # 是否包含白线缺陷：True=参与判断，False=过滤掉白线缺陷
IMG_COUNT = 3  # 随机抽取的图片数量：每次检测随机选N张图片进行检测
CONF_THRESHOLD = 0.4  # 置信度阈值：检测框置信度低于该值的缺陷不计入统计
TIMER_INTERVAL = 10  # 定时检测间隔（秒），每隔该时间自动重新取图检测
# =================================================

# 添加项目根目录到系统路径
project_root = r"D:\deeplearning\hose_inner_detect-master_2\hose_inner_detect"
sys.path.append(project_root)

from core.workers.detect_worker import DetectWorker, DETECTMSG
from db.product_config import ProductConfig

# 新增：全局变量控制定时任务启停
timer_running = True


def create_test_detect_param():
    """创建测试用的检测参数（注入用户指定的参数）"""
    param = ProductConfig()

    # 基础必要参数（原有逻辑）
    param.template_clor = 0  # 必须设置，否则会报错
    param.white_enable = False
    param.secha_enable = False
    param.color_diff_area = 100
    param.secha_max = 100
    param.secha_min = 0
    param.offset_areas = []
    param.offset_x = 0
    param.offset_y = 0
    param.sb_area = 100
    param.zy_sb_area = 50
    param.hh_length = 10
    param.sk_thres = 0.5
    param.qy_thres = 0.5
    param.cy_thres = 0.5
    param.match_thres = 0.5
    param.not_detect_mask = None

    # 注入用户自定义参数（关键：传递到detect_worker）
    param.area_threshold = AREA_THRESHOLD  # 小面积过滤阈值
    param.include_baixian = INCLUDE_BAIXIAN  # 是否包含白线
    param.img_count = IMG_COUNT  # 随机抽取图片数
    param.conf_threshold = CONF_THRESHOLD  # 置信度阈值

    return param


# 新增：定时发送检测任务的函数
def send_detect_task_periodically(queue, image_index):
    """每隔TIMER_INTERVAL秒发送一次检测任务"""
    global timer_running
    if not timer_running:
        return

    try:
        # 构造检测任务
        test_task = {
            "type": DETECTMSG.START_DETECT,
            "image_index": image_index  # 图片索引递增，方便区分每次检测
        }
        print(f"\n【定时任务】发送检测任务（索引：{image_index}），间隔：{TIMER_INTERVAL}秒")
        queue.put(test_task)

        # 递归调用：每隔TIMER_INTERVAL秒执行一次
        threading.Timer(
            TIMER_INTERVAL,
            send_detect_task_periodically,
            args=(queue, image_index + 1)
        ).start()
    except Exception as e:
        print(f"定时任务发送失败：{e}")


def test_detection():
    """测试detect_worker的检测功能（新增定时检测）"""
    global timer_running
    print("=== 开始测试===")
    # 打印用户参数，确认传递
    print(f"当前检测参数：")
    print(f"  小面积缺陷过滤阈值: {AREA_THRESHOLD}")
    print(f"  是否包含白线缺陷: {INCLUDE_BAIXIAN}")
    print(f"  随机抽取图片数量: {IMG_COUNT}")
    print(f"  置信度阈值: {CONF_THRESHOLD}")
    print(f"  定时检测间隔: {TIMER_INTERVAL}秒")  # 新增：打印定时参数

    # 创建通信队列和管道
    queue = Queue()
    parent_conn, child_conn = Pipe()

    # 创建并启动工作进程
    worker = DetectWorker(receive_queue=queue, send_pipe=child_conn)
    worker.start()

    # 等待初始化完成
    print("\n等待模型加载...")
    try:
        init_result = parent_conn.recv()
        print(f"初始化完成: {init_result}")
    except Exception as e:
        print(f"初始化失败: {e}")
        worker.terminate()
        worker.join()
        return

    # 创建测试检测参数（包含用户自定义参数）
    detect_param = create_test_detect_param()

    # 发送检测参数设置消息
    print("\n设置检测参数...")
    param_task = {
        "type": DETECTMSG.DETECT_PARAMS,
        "detect_param": detect_param,
        "product_id": 1,
        "resolution": 0.01  # 像素/毫米：分辨率参数（原有逻辑）
    }
    queue.put(param_task)

    # 给一些时间处理参数
    time.sleep(1)

    # 新增：启动定时检测任务（首次立即执行，之后每隔TIMER_INTERVAL秒执行）
    print(f"\n启动定时检测（间隔{TIMER_INTERVAL}秒），按 Ctrl+C 停止...")
    send_detect_task_periodically(queue, image_index=1)

    # 持续接收检测结果
    try:
        while timer_running:
            if parent_conn.poll(timeout=1.0):
                result = parent_conn.recv()
                print(f"\n===== 第{result.index}次检测结果 =====")
                print(f"  图片索引: {result.index}")
                print(f"  是否NG: {result.result} (0=正常, 1=异常)")
                print(f"  总缺陷数: {sum(result.nums)}")
                print(f"  各类缺陷数量: {result.nums}")
                # 打印详细统计
                if result.det:
                    print(f"  实际检测图片数: {result.det['selected_images']}")
                    print(f"  不良品数: {result.det['ng_nums']}")
                    print(f"  各类型缺陷面积: {result.det['defect_areas']}")
    except KeyboardInterrupt:
        # 捕获Ctrl+C，优雅停止
        print("\n\n用户终止程序，正在清理...")
        timer_running = False
        worker.terminate()
        worker.join()
        print("=== 测试结束 ===")


# 新增：信号处理（优雅退出）
def signal_handler(sig, frame):
    global timer_running
    timer_running = False
    print("\n收到退出信号，定时任务将停止")


if __name__ == "__main__":
    # 注册Ctrl+C信号处理
    signal.signal(signal.SIGINT, signal_handler)
    test_detection()