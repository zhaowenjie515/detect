from dataclasses import dataclass
from enum import Enum


class RESULTTYPE(Enum):
    RESULT = b"\x00"
    CONFIG = b"\x01"
    CAMERA = b"\x02"
    INIT = b"\x03"
    VERIFY = b"\x04"


@dataclass
class DetectResult:
    def __init__(
        self,
        result: int = 0,
        img=None,
        ori=None,
        det=None,
        index: int = None,
        nums: list = None,
        value=None,
        type=RESULTTYPE.RESULT,
    ):

        self.result = result
        self.img = img
        self.ori = ori
        self.det = det
        self.index = index
        self.nums = nums
        self.value = value
        self.type = type
