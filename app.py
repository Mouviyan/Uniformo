import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
from ultralytics import YOLO

MODEL_PATH = Path("best.pt")


def detect_uniform():
    image_path = filedialog.askopenfilename(
        title="Choose a student image",
        filetypes=[("Images", "*.jpg *.jpeg *.png *.bmp")]
    )
    if not image_path:
        return

    if not MODEL_PATH.exists():
        messagebox.showerror(
            "Model not found",
            "Train the AI first. Run: python train.py"
        )
        return

    try:
        model = YOLO(str(MODEL_PATH))
        result = model.predict(image_path, conf=0.35, verbose=False)[0]

        if result.boxes is None or len(result.boxes) == 0:
            output.set("No uniform items detected. Try a clearer image.")
            return

        found = {}
        for box in result.boxes:
            class_id = int(box.cls[0])
            confidence = float(box.conf[0])
            name = result.names[class_id]
            found[name] = max(found.get(name, 0), confidence)

        lines = ["Detected uniform items:"]
        for name, confidence in sorted(found.items()):
            lines.append(f"- {name}: {confidence:.0%}")

        lines.append("\nDetection complete. Please review the image manually.")
        output.set("\n".join(lines))

    except Exception as error:
        messagebox.showerror("Detection error", str(error))


root = tk.Tk()
root.title("UNIFORMO AI")
root.geometry("520x420")
root.resizable(False, False)

tk.Label(root, text="UNIFORMO", font=("Arial", 24, "bold")).pack(pady=(25, 5))
tk.Label(root, text="AI School Uniform Detection", font=("Arial", 11)).pack()

tk.Button(
    root,
    text="Choose Image and Detect",
    command=detect_uniform,
    font=("Arial", 12),
    padx=15,
    pady=8
).pack(pady=25)

output = tk.StringVar(value="Choose an image to start detection.")
tk.Label(
    root,
    textvariable=output,
    font=("Arial", 11),
    justify="left",
    wraplength=460,
    anchor="nw"
).pack(fill="both", expand=True, padx=30, pady=10)

root.mainloop()
