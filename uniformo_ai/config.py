from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STUDENTS_CSV = ROOT / "students.csv"
EVENTS_CSV = ROOT / "uniform_events.csv"
UNIFORM_MODEL = ROOT / "models" / "uniformo_uniform.pt"
PERSON_MODEL = "yolo11n.pt"  # COCO pretrained person detector; downloaded on first run.

# Keep this order identical to the class order in dataset.yaml.
UNIFORM_CLASSES = (
    "shirt",
    "trousers",
    "belt",
    "shoes",
    "id_card",
    "lanyard",
)

# Edit this set only to match the school's written uniform policy.
REQUIRED_ITEMS = frozenset(UNIFORM_CLASSES)
FACE_MATCH_TOLERANCE = 0.48
PERSON_CONFIDENCE = 0.45
UNIFORM_CONFIDENCE = 0.55
EVENT_COOLDOWN_SECONDS = 60
