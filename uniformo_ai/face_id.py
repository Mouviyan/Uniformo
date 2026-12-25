"""Local face matching against student reference photos.

Only use student photographs with school authorisation and parent/guardian
consent where required. This module does not upload images or save face
embeddings; reference photos remain in the school's local data folder.
"""
import csv
from pathlib import Path

import face_recognition

from uniformo_ai.config import FACE_MATCH_TOLERANCE, ROOT, STUDENTS_CSV


def _photo_path(value):
    path = Path(value)
    return path if path.is_absolute() else ROOT / path


def load_known_faces(csv_path=STUDENTS_CSV):
    """Return (encodings, student_records), computing encodings in memory."""
    encodings = []
    students = []
    if not Path(csv_path).exists():
        return encodings, students

    with Path(csv_path).open("r", newline="", encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            photo = (row.get("photo") or "").strip()
            if not photo:
                continue
            image_path = _photo_path(photo)
            if not image_path.is_file():
                print(f"Reference photo not found for roll {row.get('roll', '?')}")
                continue
            try:
                image = face_recognition.load_image_file(str(image_path))
                found = face_recognition.face_encodings(image)
            except Exception as error:
                print(f"Could not read face photo {image_path.name}: {error}")
                continue
            if len(found) != 1:
                print(f"Expected one face in {image_path.name}; skipped this reference.")
                continue
            encodings.append(found[0])
            students.append({
                "roll": (row.get("roll") or "").strip(),
                "name": (row.get("name") or "").strip(),
                "class": (row.get("class") or "").strip(),
            })
    return encodings, students


def identify_faces(frame_bgr, known_encodings, known_students):
    """Return face boxes and conservative identity matches for every face."""
    rgb = frame_bgr[:, :, ::-1]
    locations = face_recognition.face_locations(rgb, model="hog")
    encodings = face_recognition.face_encodings(rgb, locations)
    results = []

    for location, encoding in zip(locations, encodings):
        identity = None
        if known_encodings:
            distances = face_recognition.face_distance(known_encodings, encoding)
            order = sorted(range(len(distances)), key=lambda index: distances[index])
            best = order[0]
            clear_match = (
                distances[best] <= FACE_MATCH_TOLERANCE
                and (len(order) == 1 or distances[order[1]] - distances[best] >= 0.04)
            )
            if clear_match:
                identity = known_students[best]
        results.append({"box": location, "student": identity})
    return results
