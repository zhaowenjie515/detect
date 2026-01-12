import time
from core.services.plc_service import PLCServiceSingleton
from core.workers.plc_worker import PLC_RECIVE_MSG_TYPE


if __name__ == "__main__":
    global plc_service
    plc_service = PLCServiceSingleton().service

    plc_service.send_child_message({"type": PLC_RECIVE_MSG_TYPE.PLC_SWITCH, "value": True})

    while True:
        time.sleep(1)
        pass
