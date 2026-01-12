import datetime
from pathlib import Path

import time
from multiprocessing import Process, Queue

import cv2
from config.config import SYS_SAVE_FOLDER
from core.services.detect_result import DetectResult
import utils.my_log as myLog


def checkDir(id):
    ng = rf"{SYS_SAVE_FOLDER}\{id}\NG/"
    ok = rf"{SYS_SAVE_FOLDER}\{id}\OK/"
    ng_origin = rf"{SYS_SAVE_FOLDER}\{id}\NG_origin/"
    ng_big = rf"{SYS_SAVE_FOLDER}\{id}\NG_big/"

    Path(ng).mkdir(parents=True, exist_ok=True)
    Path(ok).mkdir(parents=True, exist_ok=True)
    Path(ng_origin).mkdir(parents=True, exist_ok=True)
    Path(ng_big).mkdir(parents=True, exist_ok=True)
    return ng, ok, ng_origin, ng_big


class SaveWorker(Process):
    """图片保存进程"""

    def __init__(self, queue: Queue, index=0):
        super(SaveWorker, self).__init__()
        self.daemo = True
        self._going = True
        self.recive_queue = queue
        self.id = index
        self.NG, self.OK, self.NG_origin, self.NG_big = checkDir(index)

    def run(self):
        myLog.info("保存图片服务初始化...")
        self.work()

    def work(self):
        while self._going:
            try:
                ret: DetectResult = self.recive_queue.get()
                save_id = ret.value
                if save_id:
                    self.NG, self.OK, self.NG_origin, self.NG_big = checkDir(save_id)
                    continue

                isNG = ret.result
                img = ret.img
                index = ret.index
                current_date = datetime.datetime.now().strftime("%Y%m%d")
                if isNG:
                    p = f"{self.NG}{current_date}/"
                    p_origin = f"{self.NG_origin}{current_date}/"
                    p_big = f"{self.NG_big}{current_date}/"

                    Path(p_origin).mkdir(parents=True, exist_ok=True)
                    Path(p_big).mkdir(parents=True, exist_ok=True)
                else:
                    p = f"{self.OK}{current_date}/"

                Path(p).mkdir(parents=True, exist_ok=True)

                timestamp = time.time()
                cv2.imwrite(f"{p}{index}_{timestamp}.jpg", img)

                if isNG:
                    if ret.det is not None:
                        cv2.imwrite(f"{p_origin}{index}_{timestamp}.jpg", ret.ori)
                        for line in ret.det:
                            # Write results
                            with open(f"{p_origin}{index}_{timestamp}.txt", "a") as f:
                                f.write(line + "\n")
                    else:
                        cv2.imwrite(f"{p_big}{index}_{timestamp}.jpg", ret.ori)

            except Exception as err:
                myLog.error(f"图片保存异常 {err}")

    def terminate(self) -> None:
        myLog.info("停止图片保存服务...")
        self._going = False
        if self.is_alive():
            super().terminate()
