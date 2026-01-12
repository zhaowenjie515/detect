from anomalib.engine.engine import Engine
from anomalib.models.image.patchcore.lightning_model import Patchcore
from anomalib.models.image.reverse_distillation.lightning_model import ReverseDistillation


if __name__ == "__main__":
    # Create the datamodule

    engine = Engine()
    engine.export(
        # model=Patchcore(),
        model=ReverseDistillation(
            backbone="wide_resnet101_2",
        ),
        export_type="torch",
        # export_root=r"E:\Source\anomalib\results\Patchcore\HFD",
        export_root=r"E:\yjlg\lm\0901\model",
        ckpt_path=r"E:\yjlg\lm\0901\result\ReverseDistillation\LV01\latest\weights\lightning\model.ckpt",
    )
