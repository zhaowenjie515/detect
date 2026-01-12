from loguru import logger

from tests.loguru_sub_process import WorkerProcess
from utils.loguru_setting import setup_logging


def filter_child_records(record):
    """过滤掉子进程的文件日志"""
    return not record["extra"].get("is_child", False)


if __name__ == "__main__":
    setup_logging()
    logger.info("***药剂铝管缺陷检测系统（V1.0.0） 202401091300***")
    try:
        1 / 0
    except Exception as e:
        logger.error("异常")
        # 只记录到错误日志
        # logger.opt(exception=True).error("操作失败")

    WorkerProcess().start()
