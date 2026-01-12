from pathlib import Path
import cv2 as cv
from ants import utils
import numpy as np

from utils.util import use_time


@use_time
def reg(template_gary, target_gary):
    _template_gary = template_gary.copy()

    moving_image = target_gary.reshape((width, _h), order="F")
    fixed_image = template_gary.reshape((width, _h), order="F")

    cudaRegistration = utils.get_lib_fn("cudaRegistration")
    Gc = cudaRegistration(fixed_image, moving_image)

    ants_img = Gc.reshape((_h, width), order="F")

    fixed_image = _template_gary.astype(np.uint8)
    ants_img = ants_img.astype(np.uint8)
    # ants_img = np.asarray(ants_img).astype(np.uint8)

    # diff_img = cv.absdiff(fixed_image, ants_img)
    return ants_img


if __name__ == "__main__":
    root = r"E:\yjlg\lm\0716"
    width = 1080

    imgs = list(Path(f"{root}\src").glob("*.jpg"))

    template = cv.imread(r"E:\yjlg\lm\0716\250713021812.jpg")
    template_gary = cv.cvtColor(template, cv.COLOR_BGR2GRAY)
    h, w = template_gary.shape[:2]

    template_gary = cv.resize(template_gary, (width, int(width / w * h)))

    # cv.imshow("template_gary", template_gary)
    # cv.waitKey(0)

    _h, width = template_gary.shape
    print(width, _h)

    for img in imgs:
        print(img.name)
        target = cv.imread(str(img))
        target_gary = cv.cvtColor(target, cv.COLOR_BGR2GRAY)
        target_gary = cv.resize(target_gary, (width, _h))

        ants_img = reg(template_gary, target_gary)

        # cv.imshow("ants_img", ants_img)
        # cv.waitKey(0)
        cv.imwrite(rf"{root}\ants\{img.name}", ants_img)
