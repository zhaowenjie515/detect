from pathlib import Path
import shutil

import os

os.environ["TRUST_REMOTE_CODE"] = "1"
os.environ["HF_HOME"] = r"hf_cache"  # 必须在导入任何 huggingface 库之前设置！

import numpy as np
import torch
from tqdm import tqdm

from anomalib.data.utils.image import generate_output_image_filename, get_image_filenames, read_image, save_image
import cv2

from anomalib.utils.post_processing import add_anomalous_label
from anomalib.deploy import TorchInferencer
from utils.util import superimpose_anomaly_map


def torch_infreence(input, output):

    root = r"E:\yjlg\lm\0908\2"
    out_dir = Path(rf"{root}\{output}")
    height = 304
    width = 1080
    shutil.rmtree(out_dir, ignore_errors=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    # inferencer = TorchInferencer(path=rf"E:\yjlg\yc\0908\2\model.pt", device="gpu")
    inferencer = TorchInferencer(path=rf"{root}\model\weights\torch\model-200-20.pt", device="gpu")

    filenames = get_image_filenames(path=rf"{root}\{input}")

    for filename in tqdm(filenames[:]):
        image = read_image(filename, as_tensor=False)
        image = cv2.resize(image, (width, height))

        predictions = inferencer.predict(image=image)

        if predictions.pred_label:
            _image = superimpose_anomaly_map(predictions.anomaly_map, predictions.image)
            image_classified = add_anomalous_label(_image, predictions.pred_score.squeeze())
            image_classified = cv2.cvtColor(image_classified, cv2.COLOR_BGR2RGB)

            file_path = generate_output_image_filename(input_path=filename, output_path=out_dir)
            save_image(filename=file_path, image=image_classified)
        # cv2.waitKey(0)
        # cv2.destroyAllWindows


if __name__ == "__main__":
    torch_infreence("OK", "res_OK")
    # torch_infreence("NG", "res_NG")
    # torch_infreence("1", "res_1")
    # torch_infreence("2", "res_2")
