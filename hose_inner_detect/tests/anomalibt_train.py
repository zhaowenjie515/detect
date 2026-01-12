import os

from utils.vertical_stretch import VerticalStretch


os.environ["HF_HOME"] = r"hf_cache"  # 必须在导入任何 huggingface 库之前设置！
import shutil
import warnings
from pathlib import Path
import torch

torch.set_float32_matmul_precision("high")
import torchvision.transforms.v2 as v2


from anomalib.data import Folder
from anomalib.models import ReverseDistillation
from anomalib.callbacks import GraphLogger


from utils.custom_engine import IEngine
import utils.my_log as myLog

warnings.filterwarnings("ignore", category=UserWarning)


if __name__ == "__main__":
    myLog.debug("=====START=====")
    # ===== 基本配置 =====
    ROOT = Path(r"E:\yjlg\lm\0908\2")  # 数据集根目录
    model_file_name = "model-200-20"
    export_root = ROOT / "model"
    result_root = ROOT / "result"
    dataset_name = "LV01"
    IMAGE_SIZE = 1088
    max_epochs = 20

    shutil.rmtree(result_root, ignore_errors=True)

    train_transform = v2.Compose(
        [
            # v2.Grayscale(num_output_channels=3),
            # v2.Resize((IMAGE_SIZE, IMAGE_SIZE), antialias=True),
            # v2.RandomHorizontalFlip(p=0.5),
            v2.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.05, hue=0.02),
            VerticalStretch(stretch_range=(0.9, 1.05)),
            # v2.ElasticTransform(alpha=30, sigma=5),
            # v2.RandomRotation(degrees=90, p=0.5),
        ]
    )

    # 验证/测试变换（不做随机增强）
    eval_transform = v2.Compose(
        [
            v2.Grayscale(num_output_channels=3),
            v2.ColorJitter(brightness=0.1, contrast=0.2, saturation=0.05, hue=0.02),
            VerticalStretch(stretch_range=(0.9, 1.05)),
        ]
    )

    # ===== 数据模块 =====
    datamodule = Folder(
        name=dataset_name,
        root=ROOT,
        normal_dir=r"normal",
        abnormal_dir=r"abnormal",
        # normal_test_dir=r"test",
        # mask_dir=r"mask",
        train_batch_size=8,
        eval_batch_size=8,
        num_workers=0,
        # test_split_mode=TestSplitMode.FROM_DIR,
        # val_split_mode=ValSplitMode.FROM_TEST,
        # val_split_ratio=0.5,
        # seed=SEED,
        # train_augmentations=train_transform,
        # val_augmentations=eval_transform,
    )

    datamodule.setup()

    # ===== 模型 =====
    # model = get_model("ReverseDistillation")  # Cfa,Cflow，Csflow,Dfkde,Dfm,Draem,Dsr,EfficientAd,Fastflow
    # Fre,Ganomaly,Padim,Patchcore,ReverseDistillation,Stfpm,Supersimplenet
    # Uflow,VlmAd,WinClip,AiVad

    # preprocessor = AnomalibModule.configure_pre_processor((1088, 1088))
    # model = ReverseDistillation(pre_trained=True, pre_processor=preprocessor)
    model = ReverseDistillation(
        backbone="wide_resnet101_2",
        visualizer=False,
        # visualizer=ImageVisualizer(
        #     fields=["image", "anomaly_map"],
        #     overlay_fields=[("image", ["anomaly_map"])],
        # ),
    )
    # ===== 训练引擎 =====
    engine = IEngine(
        max_epochs=max_epochs,
        default_root_dir=result_root,
        logger=True,
        enable_model_summary=True,
        enable_progress_bar=True,
        # accelerator="cpu",
        callbacks=[GraphLogger()],
    )
    engine.fit(datamodule=datamodule, model=model)
    myLog.debug("=====DONE=====")
    engine.export(
        # model=Patchcore(),
        model=model,
        model_file_name=model_file_name,
        export_type="torch",
        # export_root=r"E:\Source\anomalib\results\Patchcore\HFD",
        export_root=export_root,
        # ckpt_path=r"E:\Source\anomalib\results\ReverseDistillation\yc0817\latest\weights\lightning\model.ckpt",
    )

    model.teardown("fit")
    datamodule.teardown("fit")
    myLog.debug("=====END=====")
