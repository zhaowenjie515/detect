from pathlib import Path
from loguru import logger


def setup_logging():
    # 1. 移除所有现有handler
    # logger.remove()

    # # 2. 控制台输出（带颜色）
    # logger.add(
    #     sys.stderr,
    #     format=("<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | " "<level>{level: <8}</level> | " "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - " "<level>{message}</level>"),
    #     level="DEBUG",
    #     colorize=True,
    #     backtrace=True,  # 显示异常堆栈
    #     diagnose=True,  # 显示变量值
    # )

    # 3. 文件输出（按日期轮转）
    logger.add(
        Path("logs") / "log_{time:YYYY-MM-DD}.log",
        format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | {message}",
        level="INFO",
        encoding="utf-8",
        enqueue=True,  # 启用线程安全
        rotation="00:00",  # 每天午夜轮转
        retention="30 days",  # 保留30天日志
    )

    # 4. 可选：错误日志单独存储
    # logger.add(
    #     Path("logs") / "error_{time:YYYY-MM-DD}.log",
    #     format=("{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | {name}:{function}:{line} - {message}"),
    #     level="ERROR",
    #     encoding="utf-8",
    #     enqueue=True,  # 启用线程安全
    #     rotation="50 MB",  # 按大小轮转
    #     retention="7 days",  # 保留7天日志
    # )
