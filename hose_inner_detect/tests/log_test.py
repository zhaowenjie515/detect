import logging
import os
from logging.handlers import RotatingFileHandler


class EnhancedColorFormatter(logging.Formatter):
    """带颜色和位置信息的增强Formatter"""

    COLORS = {"DEBUG": "\033[36m", "INFO": "\033[34m", "WARNING": "\033[33m", "ERROR": "\033[91m", "CRITICAL": "\033[41m", "RESET": "\033[0m"}  # 青色  # 蓝色  # 黄色  # 红色  # 红底白字  # 重置颜色

    def __init__(self, fmt=None, datefmt=None, style="%", show_location=True, show_color=True):
        """
        Args:
            show_location: 是否显示位置信息(文件路径、行号、函数名)
        """
        self.show_location = show_location
        self.show_color = show_color
        base_fmt = "%(asctime)s.%(msecs)03d | %(levelname)-7s | "
        if show_location:
            base_fmt += "[%(pathname)s:%(lineno)d] %(funcName)s() | "
        base_fmt += "%(message)s"

        super().__init__(base_fmt, datefmt, style)

    def format(self, record):
        """格式化日志记录，添加颜色和位置信息"""
        # 处理路径信息，只显示相对路径
        if self.show_location and hasattr(record, "pathname"):
            record.pathname = os.path.relpath(record.pathname)

        color = self.COLORS.get(record.levelname, "")
        message = super().format(record)
        if self.show_color:
            return f"{color}{message}{self.COLORS['RESET']}"
        else:
            return message


def setup_logging(log_file=None, console_level=logging.DEBUG, file_level=logging.INFO, max_bytes=10 * 1024 * 1024, backup_count=3, show_location=True):
    """配置带位置信息的日志系统

    Args:
        show_location: 是否显示位置信息(文件路径、行号、函数名)
    """
    logger = logging.getLogger()
    logger.setLevel(logging.DEBUG)

    # 清除现有handler
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)

    # 控制台handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(console_level)

    console_formatter = EnhancedColorFormatter(datefmt="%Y-%m-%d %H:%M:%S", show_location=show_location)
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    # 文件handler
    if log_file:
        file_handler = RotatingFileHandler(log_file, maxBytes=max_bytes, backupCount=backup_count, encoding="utf-8")
        file_handler.setLevel(file_level)

        file_formatter = EnhancedColorFormatter(datefmt="%Y-%m-%d %H:%M:%S", show_location=show_location, show_color=False)
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)


if __name__ == "__main__":
    # 配置日志系统(显示位置信息)
    setup_logging(log_file="app.log", show_location=True)

    logger = logging.getLogger(__name__)

    def test_function():
        logger.debug("调试级别日志")
        logger.info("信息级别日志")
        logger.warning("警告级别日志")
        logger.error("错误级别日志")
        logger.critical("严重错误级别日志")

    test_function()
