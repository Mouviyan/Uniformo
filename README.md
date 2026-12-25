# UNIFORMO AI

A minimal Python + Tkinter application for student records and school-uniform monitoring.

## Current features

- Register, edit and delete student records.
- Prevent duplicate roll numbers.
- Save student details locally in `students.json`.
- Attach a uniform photo to a student record.
- Keep the uniform-detection button ready for the trained YOLO model.

## Run

1. Install Python.
2. Install the AI package when you are ready to use a trained model: `pip install -r requirements.txt`
3. Run: `python app.py`

The student-record features use Python's built-in libraries. AI detection stays pending until `best.pt` is trained and placed beside `app.py`.

## Train later

The training dataset uses YOLO object-detection format:

```
dataset/
  images/
    train/
    val/
  labels/
    train/
    val/
```

Each image needs a matching YOLO label file. The current classes are:

0 shirt, 1 trousers, 2 belt, 3 shoes, 4 id_card, 5 lanyard.

When the dataset is ready, run `python train.py`. The trained model is copied to `best.pt`.

Detection results identify visible items only. A person must review the image before making a uniform-compliance decision.
