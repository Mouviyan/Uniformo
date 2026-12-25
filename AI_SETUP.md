# UNIFORMO AI – First build

This is a separate AI module. It does not change or deploy the existing Tkinter dashboard.

## What this first build does

- Detects multiple people in one camera frame using a pretrained YOLO11 person detector. There is no four-person hard limit.
- Matches detected faces against student reference photos listed in the existing `students.csv`.
- Checks six custom uniform classes: `shirt`, `trousers`, `belt`, `shoes`, `id_card`, and `lanyard`.
- Writes local compliance events to `uniform_events.csv` with a 60-second duplicate-event cooldown.

## Important model limitation

The pretrained person detector does **not** know the school's uniform rules. The custom uniform detector must be trained on correctly labelled school-uniform images before monitoring can produce meaningful compliance results. Until that model exists, the camera monitor will not start.

A labelled training set must use YOLO detection labels (one text file per image, with bounding boxes for every visible uniform item). Merely placing unlabelled photos in the folder or assigning one label to a whole image is not enough for item-level detection. Class IDs must match the order in `dataset.yaml`:

0. shirt
1. trousers
2. belt
3. shoes
4. id_card
5. lanyard

Expected folders:

```
dataset/
  images/
    train/
    val/
  labels/
    train/
    val/
```

## Install on Windows

Use Python 3.11 in a virtual environment. From the repository root:

```powershell
py -3.11 -m venv .venv
.venv\\Scripts\\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The `face-recognition` package depends on dlib, which can be difficult to install on some Windows/Python combinations. If installation fails, stop and share the exact error rather than installing random wheels.

## Train and run

After the labelled dataset is ready:

```powershell
python train_uniform_model.py
python -m uniformo_ai.camera_monitor
```

The first run downloads the pretrained YOLO11 nano weights. The custom model is saved locally as `models/uniformo_uniform.pt`.

## Student photo and privacy requirements

- Add one clear, authorised reference photo per student to the student record.
- Store student photos locally; do not commit photos, face data, attendance records, or event logs to GitHub.
- Obtain school authorisation and parent/guardian consent where required before processing student faces.
- This prototype computes face encodings in memory and does not save face embeddings. It does not upload student images to a cloud service.
- Face matching can be wrong. Unknown or ambiguous faces are not assigned to a student and do not create a defaulter event.
- Detection failures, occlusion, poor lighting, or an untrained model can produce incorrect uniform results. Do not use this prototype as the sole basis for disciplinary action.

## Current status

This is the initial integration scaffold. It has not yet been run against your camera or labelled dataset. Model accuracy cannot be claimed until training and testing on separate school images are completed.
