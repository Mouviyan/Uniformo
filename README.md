# UNIFORMO AI

A small Python + Tkinter application for detecting school uniform items with a YOLO model.

## Detect

1. Install Python.
2. Install the AI package: `pip install -r requirements.txt`
3. Put the trained model file `best.pt` in this folder.
4. Run: `python app.py`

## Train the model

The dataset must be labelled in YOLO object-detection format:

```
dataset/
  images/
    train/
    val/
  labels/
    train/
    val/
```

Each image must have a matching text label file. The class IDs are:

0 shirt, 1 trousers, 2 belt, 3 shoes, 4 id_card, 5 lanyard.

After preparing the dataset, run:

```
python train.py
```

The trained model is copied to `best.pt`, which the Tkinter app uses.

Detection results identify visible items only. A person should review the image before making a uniform-compliance decision.
