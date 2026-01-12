# encoding: utf-8
from enum import Enum
import hashlib
import subprocess
from pathlib import Path
from datetime import datetime

from config.config import SYS_AUTH_FOLDER, SYS_AUTH_KEY, SYS_AUTH_PERMANENT_FILE
from utils.aes import PrpCrypt


def hash_msg(msg):
    sha256 = hashlib.sha256()
    sha256.update(msg.encode("utf-8"))
    res = sha256.hexdigest()
    return res


def md5_16(text):
    # md5 16位加密
    md5 = hashlib.md5()
    md5.update(text.encode("utf-8"))
    return md5.hexdigest()[8:24]


def check_md5_16(psw):
    # 读取生成的MD5文件
    # 比较文件MD5 和 md5_16(self.psw)的值
    input_md = _imread_md5()
    in_md = md5_16(psw)
    if in_md == input_md:
        return True, in_md
    else:
        return False, in_md


# 获取MD5文件位置
def _imread_md5():
    path = Path(SYS_AUTH_PERMANENT_FILE)
    if path.exists():
        with open(str(path), "r", encoding="utf-8") as f:
            lic_msg = f.read()
            return lic_msg
    else:
        return None


class AUTH_STATE(Enum):
    AUTH_SUCCESS = b"\x00"  # 验证成功
    AUTH_FAIL = b"\x01"  # 验证失败
    AUTH_EXPIRED = b"\x02"  # 许可证过期
    AUTH_PERMANENT = b"\x03"  # 永久授权


class AuthService:
    """
    许可证验证类
    功能：验证用户许可证的有效性，包括密码验证和日期验证
    """

    def __init__(self):
        """初始化方法，暂无需要初始化的属性"""
        pass

    @staticmethod
    def check_psw(psw):
        """
        验证许可证中的加密密码

        参数:
            psw (str): 用户输入的加密密码字符串

        返回:
            bool: 验证结果，True表示密码正确，False表示错误

        实现逻辑:
            1. 获取本机MAC地址
            2. 使用特定算法("rank"+MAC地址)生成哈希值
            3. 比较生成的哈希值与用户输入的密码
        """
        mac_addr = AuthService.get_mac_address()  # 获取本机MAC地址
        hashed_msg = hash_msg("rank" + str(mac_addr).lower())  # 生成验证哈希值
        if psw == hashed_msg:  # 密码验证
            return True
        else:
            return False

    @staticmethod
    def check_date(lic_date):
        """
        验证许可证有效期

        参数:
            lic_date (str): 许可证中的到期日期字符串(ISO格式)

        返回:
            bool: 验证结果，True表示在有效期内，False表示已过期

        实现逻辑:
            1. 获取当前系统时间
            2. 比较许可证到期日与当前日期
            3. 计算剩余天数
        """
        current_time = datetime.now().isoformat()  # 获取当前ISO格式时间
        # 将字符串转换为datetime对象进行比较
        current_time_array = datetime.strptime(current_time, "%Y-%m-%dT%H:%M:%S.%f")
        lic_date_array = datetime.strptime(lic_date, "%Y-%m-%dT%H:%M:%S")

        remain_days = lic_date_array - current_time_array  # 计算时间差
        remain_days = remain_days.days  # 获取天数差

        if remain_days < 0:  # 过期判断
            return False
        else:
            return True

    @staticmethod
    def get_authorization_days():
        """
        获取授权激活日期

        返回:
            str: 当前系统时间的ISO格式字符串(空格分隔)

        说明:
            用于用户首次激活时记录激活日期
        """
        active_date = datetime.now().isoformat(sep=" ")  # 获取当前时间(空格分隔格式)
        return active_date

    @staticmethod
    def get_mac_address():
        UUID = str(subprocess.check_output("wmic csproduct get UUID"), "utf-8").split("\n")[1].strip()
        return UUID

    @staticmethod
    def auth(lic):
        """
        验证许可证

        参数:
            psw (str): 用户输入的加密密码字符串
            lic_date (str): 许可证中的到期日期字符串(ISO格式)

        返回:
            bool: 验证结果，True表示许可证有效，False表示无效
        """
        pc = PrpCrypt(SYS_AUTH_KEY)  # 初始化密钥
        license_str = pc.decrypt(bytes(lic, encoding="utf8"))
        license_dic = eval(license_str)  # 安全解析

        required_keys = {"time_str", "psw"}
        if not all(key in license_dic for key in required_keys):
            return False, None

        auth_psw = license_dic["psw"]
        auth_date = license_dic["time_str"]

        check_psw_result = AuthService.check_psw(auth_psw)
        check_time_result = AuthService.check_date(auth_date)
        check_md5_result, _ = check_md5_16(auth_psw)
        formatted_time = str(auth_date).replace("T", " ")

        if not check_psw_result:
            return AUTH_STATE.AUTH_FAIL, None

        if check_md5_result:
            return AUTH_STATE.AUTH_PERMANENT, None

        if check_time_result:
            return AUTH_STATE.AUTH_SUCCESS, formatted_time
        return AUTH_STATE.AUTH_EXPIRED, formatted_time

    @staticmethod
    def permanent(code: str):
        """
        永久激活

        参数:
            code (str): 永久激活码

        返回:
            bool: 验证结果，True表示许可证有效，False表示无效
        """
        license_files = list(Path(SYS_AUTH_FOLDER).glob("*.lic"))
        if len(license_files) == 0:
            return False

        # 2. 读取文件内容
        license_file = license_files[0]

        with open(license_file, "r", encoding="utf-8") as f:
            lic_msg = f.read().strip()  # 读取并去除空白字符

        pc = PrpCrypt(SYS_AUTH_KEY)  # 初始化密钥
        license_str = pc.decrypt(bytes(lic_msg, encoding="utf8"))
        license_dic = eval(license_str)  # 安全解析

        required_keys = {"time_str", "psw"}
        if not all(key in license_dic for key in required_keys):
            return False

        auth_psw = license_dic["psw"]
        _, auth_code = check_md5_16(auth_psw)
        aus = auth_code == code
        if aus:
            with open(str(Path(SYS_AUTH_PERMANENT_FILE)), "w") as f:
                f.write(code)
        return aus

    @staticmethod
    def check_permanent():
        """
        验证是否已永久激活
        """
        license_files = list(Path(SYS_AUTH_FOLDER).glob("*.lic"))
        if len(license_files) == 0:
            return False

        # 2. 读取文件内容
        license_file = license_files[0]

        with open(license_file, "r", encoding="utf-8") as f:
            lic_msg = f.read().strip()  # 读取并去除空白字符

        pc = PrpCrypt(SYS_AUTH_KEY)  # 初始化密钥
        license_str = pc.decrypt(bytes(lic_msg, encoding="utf8"))
        license_dic = eval(license_str)  # 安全解析

        required_keys = {"time_str", "psw"}
        if not all(key in license_dic for key in required_keys):
            return False

        auth_psw = license_dic["psw"]
        res, _ = check_md5_16(auth_psw)
        return res
