from datetime import datetime
import sys


class LogLevel:
    DEBUG = "\033[36m"  # 青色
    INFO = "\033[34m"  # 蓝色
    WARNING = "\033[33m"  # 黄色
    ERROR = "\033[91m"  # 红色
    RESET = "\033[0m"  # 重置颜色


def _log(level: str, color: str, msg: str, *args, **kwargs):
    """统一的日志打印函数

    Args:
        level: 日志级别字符串
        color: 颜色代码
        msg: 日志消息
        *args: 格式化参数
        ​**kwargs:
            exc_info: 是否打印异常信息
            file: 输出文件对象，默认为sys.stderr
    """
    timestamp = datetime.now().isoformat(timespec="milliseconds")
    formatted_msg = str(msg).format(*args) if args else str(msg)

    # output_file = kwargs.get("file", sys.stderr if level == "ERROR" else sys.stdout)

    # 构建日志行
    log_line = f"{color}{timestamp} | {level.ljust(8)} | {formatted_msg}{LogLevel.RESET}\n"

    # 处理异常信息
    if kwargs.get("exc_info"):
        import traceback

        log_line += f"\n{traceback.print_exc()}\n"

    # print(log_line, file=output_file, flush=True, end="")
    print(log_line, end="")


def debug(msg, *args, **kwargs):
    """调试级别日志"""
    _log("DEBUG", LogLevel.DEBUG, msg, *args, **kwargs)


def info(msg, *args, **kwargs):
    """信息级别日志"""
    _log("INFO", LogLevel.INFO, msg, *args, **kwargs)


def warning(msg, *args, **kwargs):
    """警告级别日志"""
    _log("WARNING", LogLevel.WARNING, msg, *args, **kwargs)


def error(msg, *args, **kwargs):
    """错误级别日志"""
    _log("ERROR", LogLevel.ERROR, msg, *args, **kwargs)
