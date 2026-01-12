from multiprocessing import Process

from loguru import logger


class WorkerProcess(Process):
    """子进程工作函数"""

    logger.info("这条日志不会保存到文件")
    logger.info("这条日志不会保存到文件")
    logger.info("这条日志不会保存到文件")
    logger.info("这条日志不会保存到文件")
    logger.info("这条日志不会保存到文件")
    logger.info("这条日志不会保存到文件")
    logger.info("这条日志不会保存到文件")
    logger.info("这条日志不会保存到文件")
    logger.info("这条日志不会保存到文件")
    logger.info("这条日志不会保存到文件")
