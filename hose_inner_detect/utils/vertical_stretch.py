import torch
import torch.nn.functional as F
from torchvision.transforms.v2 import Transform
from torchvision.tv_tensors import Image


class VerticalStretch(Transform):
    def __init__(self, stretch_range=(0.8, 1.5)):
        super().__init__()
        self.stretch_range = stretch_range

    def transform(self, inpt, params):
        img = inpt.as_subclass(torch.Tensor)
        _, h, w = img.shape

        # 生成随机拉伸系数
        stretch_factor = torch.empty(1).uniform_(*self.stretch_range).item()
        new_h = int(h * stretch_factor)

        # 执行拉伸
        img_stretched = F.interpolate(img.unsqueeze(0), size=(new_h, w), mode="bicubic", align_corners=False).squeeze(0)

        # 裁剪或填充
        if new_h > h:
            start_y = torch.randint(0, new_h - h, (1,)).item()
            return Image(img_stretched[:, start_y : start_y + h, :])
        else:
            pad_top = (h - new_h) // 2
            pad_bottom = h - new_h - pad_top
            return Image(F.pad(img_stretched, (0, 0, pad_top, pad_bottom), mode="reflect"))
