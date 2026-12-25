"""Train UNIFORMO's custom six-class uniform detector from labelled images."""
from pathlib import Path
import shutil

from ultralytics import YOLO

from uniformo_ai.config import ROOT, UNIFORM_MODEL

DATA_CONFIG = ROOT / "dataset.yaml"


def main():
    if not DATA_CONFIG.is_file():
        raise SystemExit("dataset.yaml was not found.")

    dataset_dir = ROOT / "dataset"
    if not dataset_dir.exists():
        raise SystemExit(
            "Dataset folder is missing. Create dataset/images/train, "
            "dataset/images/val, dataset/labels/train and dataset/labels/val. "
            "Each image needs a matching YOLO-format label file."
        )

    print("Starting training from the pretrained YOLO11 nano model...")
    model = YOLO("yolo11n.pt")
    result = model.train(
        data=str(DATA_CONFIG),
        epochs=80,
        imgsz=640,
        batch=8,
        project=str(ROOT / "runs"),
        name="uniformo_uniform",
        patience=15,
    )

    best_weights = Path(result.save_dir) / "weights" / "best.pt"
    if not best_weights.is_file():
        raise SystemExit("Training finished, but best.pt was not created.")

    UNIFORM_MODEL.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(best_weights, UNIFORM_MODEL)
    print(f"Uniform model saved to: {UNIFORM_MODEL}")
    print("Next: run python -m uniformo_ai.camera_monitor")


if __name__ == "__main__":
    main()
