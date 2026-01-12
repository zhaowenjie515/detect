from pathlib import Path

import cv2
from core.algorithm.white_detect import ImageComparator


ic = ImageComparator()
if __name__ == "__main__":

    target = r"E:\yjlg\MOCK\empty\white_empty\3_51351_1695842562.4190748.jpg"
    target_feat = ic.get_feature(target)

    empties = list(Path(r"E:\yjlg\MOCK\empty\white_empty\src").glob("*.jpg"))
    for empty in empties:
        e_sim = ic.check_empty(empty, target_feat)
        if e_sim > 0.7:
            NG = -1
            break
        else:
            NG = 1

    print(NG, empty)

    print(ic.get_feature.cache_info())
