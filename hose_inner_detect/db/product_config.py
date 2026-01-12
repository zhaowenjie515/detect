import json
from dataclasses import dataclass, asdict, field
from typing import List


@dataclass
class CameraConfig:
    line_rate: int = 0
    width: int = 1400
    height: int = 1200
    horizontal_offset: int = 0
    exposure_time: float = 50.0
    gamma_enable: bool = False
    reverse_scan: bool = False

    @property
    def line_rate_enable(self) -> bool:
        return self.line_rate > 0

    @classmethod
    def from_json(cls, json_str: str) -> "CameraConfig":
        return cls(**json.loads(json_str))

    @classmethod
    def from_dict(cls, data: dict) -> "CameraConfig":
        return cls(**data)

    def to_dict(self) -> dict:
        return asdict(self)

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2)


@dataclass
class ProductConfig:
    template: str = None
    hd_area: float = 0.0
    hfbx_enable: bool = False
    gw_enable: bool = False
    match_thres: float = 0.7
    distance: int = 12

    def __post_init__(self):
        # 临时存储，但不包含在数据类字段中
        self._not_detect_mask = None
        self._template_clor = None

    @property
    def not_detect_mask(self):
        return self._not_detect_mask

    @not_detect_mask.setter
    def not_detect_mask(self, value):
        self._not_detect_mask = value

    @property
    def template_clor(self):
        return self._template_clor

    @template_clor.setter
    def template_clor(self, value):
        self._template_clor = value

    @classmethod
    def from_json(cls, json_str: str) -> "ProductConfig":
        return cls(**json.loads(json_str))

    @classmethod
    def from_dict(cls, data: dict) -> "ProductConfig":
        return cls(**data)

    def to_dict(self) -> dict:
        return asdict(self)

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2)
