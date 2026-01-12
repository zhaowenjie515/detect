import ctypes
from functools import wraps

from pathlib import Path
import re
import time
from PIL import Image, ImageDraw, ImageFont
from PySide6.QtGui import QImage
import psutil
import torch
import utils.my_log as logger

import cv2 as cv
from PySide6.QtCore import QTimer
import numpy as np
from Crypto.Cipher import AES
from Crypto.Hash import SHA256
from Crypto.Util.Padding import unpad


def use_time(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        start = cv.getTickCount()
        func = fn(*args, **kwargs)
        end = cv.getTickCount()
        logger.debug(f"{fn.__name__}执行耗时：{(end - start) / cv.getTickFrequency()} 秒")
        return func

    return wrapper


def qt_debounce(timeout=300):
    """简化版防抖装饰器"""

    def decorator(func):
        # 存储每个实例的计时器
        timers = {}
        datas = {}

        @wraps(func)
        def wrapper(*args, **kwargs):

            # 获取实例对象（第一个参数默认为self）
            instance = args[0] if args else None

            # 非实例方法直接执行
            if instance is None:
                return func(*args, **kwargs)

            # 获取或创建计时器
            if instance not in timers:
                timers[instance] = QTimer(instance)
                timers[instance].setSingleShot(True)

            if instance not in datas or datas[instance] != args[1]:
                datas[instance] = args[1]
                if timers[instance].isActive():
                    timers[instance].timeout.disconnect()
                timers[instance].timeout.connect(lambda: func(*args, **kwargs))

            # 重置计时器
            timers[instance].start(timeout)

        return wrapper

    return decorator


def sleep_ms(milliseconds, start_time=None):
    if start_time is None:
        start_time = time.perf_counter()
    while (time.perf_counter() - start_time) * 1000 < milliseconds:
        time.sleep(0.01)


def is_valid_folder_name(text):
    pattern = r'^[^\\/:*?"<>|]+[^\\/:*?"<>| ]{0,253}$'
    if re.match(pattern, text) is None:
        return False

    for char in text:
        if "\u4e00" <= char <= "\u9fff":
            return False
    return True


def load_config(path: str) -> dict:
    import yaml

    # 读取本地 YAML 文件
    file_path = Path(path)

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return yaml.safe_load(file)
    except FileNotFoundError:
        print("文件未找到")
    except yaml.YAMLError:
        print("YAML 解析错误")
    return {}


# 获取选取设备信息的索引，通过[]之间的字符去解析
def TxtWrapBy(start_str, end, all):
    start = all.find(start_str)
    if start >= 0:
        start += len(start_str)
        end = all.find(end, start)
        if end >= 0:
            return all[start:end].strip()


# 将返回的错误码转换为十六进制显示
def ToHexStr(num):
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


# 推荐方式 图片转换
def pixmap_to_cv_img(pixmap):
    qImg = pixmap.toImage()
    qImg = qImg.convertToFormat(QImage.Format_RGB888)

    # 使用 numpy.frombuffer 直接读取数据
    ptr = qImg.bits()
    arr = np.frombuffer(ptr, dtype=np.uint8).reshape(qImg.height(), qImg.width(), 3)

    # OpenCV 使用 BGR 格式，需转换
    return cv.cvtColor(arr, cv.COLOR_RGB2BGR)


raw_key = "8207c7d828461b00a23010600c872fae382c04492b3f057d2b801a0830d15319"


def hash_key(key):
    key = str.encode(key)
    sha = SHA256.new()
    sha.update(key)
    hashed_key = sha.digest().hex().upper()
    return hashed_key[:16].encode()


def decrypt_string_cbc(model_file):
    try:
        with open(model_file, "rb") as f:
            file_content = f.read()
        # 提取 IV 和密文
        iv = file_content[:16]  # IV 的长度是 16 字节
        ct = file_content[16:]  # 剩余部分是密文

        key = hash_key(raw_key)
        cipher = AES.new(key, AES.MODE_CBC, iv=iv)  # 使用 IV 创建解密器
        decrypted_data = unpad(cipher.decrypt(ct), AES.block_size)  # 解密并去填充

        return decrypted_data  # 返回解密后的数据
    except Exception as e:
        print("Decryption error: ", e)
        return None


def decrypt_string_gcm(model_file):
    try:
        with open(model_file, "rb") as f:
            file_content = f.read()
        # 提取 nonce、标签和密文
        nonce = file_content[:16]  # GCM nonce（IV）的长度一般是16字节
        tag = file_content[16:32]  # 标签的长度一般是16字节
        ct = file_content[32:]  # 其余部分是密文

        key = hash_key(raw_key)
        cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)  # 使用 nonce 创建解密器
        decrypted_data = cipher.decrypt_and_verify(ct, tag)  # 解密并验证标签

        return decrypted_data  # 返回解密后的数据
    except Exception as e:
        print("Decryption error: ", e)
        return None


def get_pid(pname):
    result = []
    for proc in psutil.process_iter():
        if proc.name() == pname:
            result.append(proc.pid)
    return result


def check_exe_isrunning():
    """
    检查某个软件是否可以正常运行
    True: 可以正常运行
    False: 不运行软件
    """
    pid = get_pid("main.exe")
    if pid is None or len(pid) <= 1:
        return False
    else:
        return True


def activate_window(window_title="Main Window"):
    """
    激活指定窗口（使其获得焦点并显示在最前面）
    :param window_title: 窗口标题（如 "Main Window"）
    :return: True 成功激活，False 失败
    """
    # 查找窗口句柄
    hwnd = ctypes.windll.user32.FindWindowW(None, window_title)
    if hwnd == 0:
        logger.debug(f"未找到标题为 '{window_title}' 的窗口")
        return False

    # 恢复窗口（如果最小化）
    ctypes.windll.user32.ShowWindow(hwnd, 9)  # SW_RESTORE = 9

    # 激活窗口
    success = ctypes.windll.user32.SetForegroundWindow(hwnd)
    if not success:
        logger.debug("激活窗口失败（可能权限不足）")
        return False
    return True


def get_contrast_bg(text_color, min_contrast=4.5):
    """
    智能生成符合对比度要求的背景色
    参数:
        text_color: BGR格式文字颜色
        min_contrast: 最小WCAG对比度要求（默认4.5:1）
    返回:
        BGR格式背景色
    """

    def wcag_contrast(c1, c2):
        # WCAG对比度计算
        c1 = np.array(c1) / 255.0
        c2 = np.array(c2) / 255.0
        l1 = 0.2126 * c1[2] + 0.7152 * c1[1] + 0.0722 * c1[0]  # RGB转亮度
        l2 = 0.2126 * c2[2] + 0.7152 * c2[1] + 0.0722 * c2[0]
        return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)

    # 首选项：互补色方案
    hsv = cv.cvtColor(np.uint8([[text_color]]), cv.COLOR_BGR2HSV)[0][0]
    comp_hue = (hsv[0] + 90) % 180  # 色相偏移90度获得协调对比
    candidate = cv.cvtColor(np.uint8([[[comp_hue, 180, 220]]]), cv.COLOR_HSV2BGR)[0][0]
    candidate = [int(x) for x in candidate]

    # 验证对比度
    if wcag_contrast(text_color, candidate) >= min_contrast:
        return candidate

    # 备选方案：亮度反转
    brightness = 0.299 * text_color[2] + 0.587 * text_color[1] + 0.114 * text_color[0]
    return [0, 0, 0] if brightness > 128 else [255, 255, 255]


def draw_text_with_bg(img, text, position, font_scale, color, thickness=2, padding=8):
    """
    优化版文字绘制函数
    参数:
        padding: 背景与文字的边距（默认8像素）
    """
    font = cv.FONT_HERSHEY_SIMPLEX

    # 更精确的文本尺寸计算（考虑自定义字体时可能存在的基线偏移）
    (text_width, text_height), baseline = cv.getTextSize(text, font, font_scale, thickness)

    # 计算背景区域（包含基线偏移补偿）
    x, y = position
    bg_top_left = (x, y - text_height - padding + baseline // 2)
    bg_bottom_right = (x + text_width + padding, y + padding + baseline // 2)

    # 生成智能背景色
    bg_color = get_contrast_bg(color)

    cv.rectangle(img, bg_top_left, bg_bottom_right, bg_color, -1)
    cv.putText(img, text, position, font, font_scale, color, thickness)


def cv2ImgAddText(img, text, coords, textColor=(255, 255, 0), textSize=15, boxColor=(0, 255, 0), boxThickness=2, message=None):
    b, g, r = boxColor
    boxColor = (r, g, b)
    x, y, w, h = coords
    if isinstance(img, np.ndarray):  # 判断是否OpenCV图片类型
        img = Image.fromarray(cv.cvtColor(img, cv.COLOR_BGR2RGB))
    # 创建一个可以在给定图像上绘图的对象
    draw = ImageDraw.Draw(img)
    # 字体的格式
    # fontStyle = ImageFont.truetype('simkai.ttf', textSize, encoding="utf-8") # MAC
    fontStyle = ImageFont.truetype(Path(r"resources\font\simkai.ttf"), textSize, encoding="utf-8")  # Windows

    draw.rectangle(((x, y), (x + w, y + h)), outline=boxColor, width=boxThickness)
    # 绘制文本
    draw.text((20, 20), text, textColor, font=fontStyle)
    draw.text((20, 40), message, textColor, font=fontStyle)
    # 转换回OpenCV格式
    return cv.cvtColor(np.asarray(img), cv.COLOR_RGB2BGR)


def calculate_lateral_resolution(
    p: float,
    l: float,
    r: float,
    f: int,
) -> float:
    """
    计算图像横向分辨率

    参数:
        p (float): 像元尺寸（单位：毫米，例如7μm需输入0.007）
        l (float): 物距（镜头前主点到芯棒中心的距离，单位：毫米）
        r (float): 生产管径（单位：毫米）
        src_w (int): 模板图的宽度（像素）
        src_h (int): 模板图的高度（像素）
        detect_w (int): 检出图片的宽度（像素）

    返回:
        Tuple[float, float]: 元组 (横向分辨率, 纵向分辨率) 单位：毫米/像素

    异常:
        ValueError: 输入参数不符合物理约束时抛出
    """
    # 参数校验
    if l <= 0 or r <= 0:
        raise ValueError("物距(l)和管径(r)必须大于0")
    if l <= r / 2:
        raise ValueError("物距(l)必须大于管径半径(r/2)")
    if p <= 0:
        raise ValueError("像元尺寸和检测宽度必须大于0")

    # 计算有效物距
    u = l - r / 2

    # TODO 更换镜头时，需要修改此处的拟合函数。依据放大倍率、物象距离拟合
    # 横向分辨率计算
    if f == 20:
        src_size_w = p * u / 20.05  # 镜头焦距为20mm时模板图的横向分辨率
    else:
        src_size_w = (p * (u + 30)) / 25.8  # 镜头焦距为25mm时模板图的横向分辨率
    # res_a = (src_size_w * src_w) / 1080  # 检出图片的横向分辨率
    # 像素的面积
    res = src_size_w
    return round(res, 6)


def calculate_axial_resolution(
    v: float,
    h: float,
) -> int:
    """
    计算图像纵向分辨率

    参数:
        v (float): 芯棒转速（r/s）
        h (float): 行频（Hz）
    返回:
        Tuple[float, float]: 元组 (横向分辨率, 纵向分辨率) 单位：毫米/像素

    异常:
        ValueError: 输入参数不符合物理约束时抛出
    """
    src_height = h / v

    return int(src_height)


def superimpose_anomaly_map(
    anomaly_map: torch.Tensor,
    image: torch.Tensor,
    threshold: float = 0.37,
) -> np.ndarray:
    """
    输入:
        anomaly_map: torch.Tensor [H, W] 或 [1, H, W]（取值范围 0~1）
        image: torch.Tensor [C, H, W] 或 [1, C, H, W]（取值范围 0~1）
    输出:
        np.ndarray [H, W, C]（uint8，带边界框的可视化结果）
    """
    # --- 1. 确保输入是CPU上的Tensor，并移除多余维度 ---
    anomaly_map = anomaly_map.detach().cpu().squeeze()  # [H, W]
    image = image.detach().cpu().squeeze()  # [C, H, W]

    # --- 2. 转换图像为uint8格式 ---
    if image.dtype != torch.uint8:
        image = (image * 255).to(torch.uint8)  # 直接使用PyTorch转换

    # --- 3. 生成异常区域的二值掩码 ---
    mask = torch.zeros_like(anomaly_map, dtype=torch.uint8)
    mask[anomaly_map > threshold] = 255

    # --- 4. 转换为NumPy数组（OpenCV处理需要）---
    image_np = image.permute(1, 2, 0).numpy()  # [H, W, C]

    if image_np.shape[2] == 3:  # 如果是RGB
        image_np = cv.cvtColor(image_np, cv.COLOR_RGB2BGR)  # RGB → BGR
    mask_np = mask.numpy()  # [H, W]

    mask_np = cv.resize(mask_np, (image_np.shape[1], image_np.shape[0]))

    # --- 5. 查找轮廓并绘制边界框 ---
    contours, _ = cv.findContours(mask_np, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)
    for contour in contours:
        x, y, w, h = cv.boundingRect(contour)
        cv.rectangle(image_np, (x, y), (x + w, y + h), (255, 0, 0), 1)

    return image_np
