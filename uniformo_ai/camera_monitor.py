"""Detect multiple people, identify enrolled faces and check uniform items."""
import csv
import time
from datetime import datetime
from pathlib import Path

import cv2
from ultralytics import YOLO

from uniformo_ai.config import (
    EVENTS_CSV,
    EVENT_COOLDOWN_SECONDS,
    PERSON_CONFIDENCE,
    PERSON_MODEL,
    REQUIRED_ITEMS,
    UNIFORM_CONFIDENCE,
    UNIFORM_MODEL,
)
from uniformo_ai.face_id import identify_faces, load_known_faces


def append_event(student, status, missing_items):
    new_file = not EVENTS_CSV.exists()
    with EVENTS_CSV.open("a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        if new_file:
            writer.writerow(["timestamp", "roll", "name", "class", "status", "missing_items"])
        writer.writerow([
            datetime.now().astimezone().isoformat(timespec="seconds"),
            student["roll"], student["name"], student["class"], status,
            ", ".join(sorted(missing_items))
        ])


def center_inside(box, x, y):
    x1, y1, x2, y2 = box
    return x1 <= x <= x2 and y1 <= y <= y2


def main():
    if not UNIFORM_MODEL.is_file():
        raise SystemExit(
            "Uniform model is not trained yet. Add labelled images in the dataset "
            "folder and run: python train_uniform_model.py"
        )

    print("Loading person detector and school uniform model...")
    person_model = YOLO(PERSON_MODEL)
    uniform_model = YOLO(str(UNIFORM_MODEL))
    known_encodings, known_students = load_known_faces()
    print(f"Loaded {len(known_students)} student face reference(s).")
    print("Starting camera. Press Q to quit.")

    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        raise SystemExit("Could not open camera. Check camera access and try again.")

    last_logged = {}
    try:
        while True:
            ok, frame = camera.read()
            if not ok:
                print("Camera frame could not be read.")
                break

            person_result = person_model(
                frame, classes=[0], conf=PERSON_CONFIDENCE, verbose=False
            )[0]
            uniform_result = uniform_model(
                frame, conf=UNIFORM_CONFIDENCE, verbose=False
            )[0]
            face_results = identify_faces(frame, known_encodings, known_students)

            people = []
            if person_result.boxes is not None:
                for box in person_result.boxes:
                    coords = tuple(int(value) for value in box.xyxy[0].tolist())
                    people.append({"box": coords, "items": set(), "student": None})

            if uniform_result.boxes is not None:
                for box in uniform_result.boxes:
                    class_id = int(box.cls[0].item())
                    class_name = uniform_model.names[class_id]
                    if class_name not in REQUIRED_ITEMS:
                        continue
                    x1, y1, x2, y2 = box.xyxy[0].tolist()
                    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
                    candidates = [p for p in people if center_inside(p["box"], cx, cy)]
                    if candidates:
                        smallest = min(
                            candidates,
                            key=lambda p: (p["box"][2] - p["box"][0]) *
                                           (p["box"][3] - p["box"][1])
                        )
                        smallest["items"].add(class_name)

            for face in face_results:
                top, right, bottom, left = face["box"]
                face_x, face_y = (left + right) / 2, (top + bottom) / 2
                candidates = [p for p in people if center_inside(p["box"], face_x, face_y)]
                if candidates:
                    person = min(
                        candidates,
                        key=lambda p: (p["box"][2] - p["box"][0]) *
                                       (p["box"][3] - p["box"][1])
                    )
                    person["student"] = face["student"]

            now = time.time()
            for person in people:
                x1, y1, x2, y2 = person["box"]
                student = person["student"]
                missing = REQUIRED_ITEMS - person["items"]
                if student:
                    status = "DEFAULTER" if missing else "COMPLIANT"
                    label = f"{student['name']} | {status}"
                    event_key = (student["roll"], status, tuple(sorted(missing)))
                    if now - last_logged.get(event_key, 0) >= EVENT_COOLDOWN_SECONDS:
                        append_event(student, status, missing)
                        last_logged[event_key] = now
                else:
                    label = "Unknown student"

                cv2.rectangle(frame, (x1, y1), (x2, y2), (40, 180, 80), 2)
                cv2.putText(frame, label, (x1, max(24, y1 - 8)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.55, (40, 180, 80), 2)
                if student and missing:
                    detail = "Missing: " + ", ".join(sorted(missing))
                    cv2.putText(frame, detail, (x1, min(frame.shape[0] - 10, y2 + 20)),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 255), 1)

            cv2.putText(frame, f"People detected: {len(people)}", (12, 28),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.imshow("UNIFORMO AI - Multi-student monitoring", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
