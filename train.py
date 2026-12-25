from pathlib import Path
from shutil import copy2
from ultralytics import YOLO

DATA_FILE = Path("dataset.yaml")

if not DATA_FILE.exists():
    raise SystemExit("Create dataset.yaml and add your labelled training images first.")

model = YOLO("yolo11n.pt")
model.train(
    data=str(DATA_FILE),
    epochs=30,
    imgsz=640,
    project="training",
    name="uniformo",
    exist_ok=True
)

trained_model = Path("training/uniformo/weights/best.pt")
if not trained_model.exists():
    raise SystemExit("Training finished, but best.pt was not found.")

copy2(trained_model, "best.pt")
print("UNIFORMO AI training complete. Model saved as best.pt")
