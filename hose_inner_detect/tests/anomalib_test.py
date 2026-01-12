from __future__ import annotations
import typing_extensions

from core.services.anomalib_service import AnomalibServiceSingleton, AnomalibService


import sys


from PySide6.QtWidgets import QApplication

from core.workers.anomalib_worker import AnomalibWorker


if __name__ == "__main__":
    app = QApplication(sys.argv)
    anomlib_service = AnomalibServiceSingleton().service
    # # anomlib_service = AnomalibService()
    anomlib_service.set_id_code(1, "T22222")

    # worker = AnomalibWorker(
    #     1,
    #     r"D:\rank\saveImg\Test0725\OK\20250725",
    # )
    # worker.start()

    # 阻塞
    app.exec()
