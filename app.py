import json
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

DATA_FILE = Path("students.json")
MODEL_FILE = Path("best.pt")


def load_students():
    if DATA_FILE.exists():
        try:
            return json.loads(DATA_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            messagebox.showerror("Data error", "students.json could not be read.")
    return []


students = load_students()
selected_photo = ""
editing_key = None


def save_students():
    DATA_FILE.write_text(json.dumps(students, indent=2), encoding="utf-8")


def refresh_list():
    for item in table.get_children():
        table.delete(item)
    for student in students:
        table.insert("", "end", values=(
            student["roll"], student["name"], student["class"],
            Path(student.get("photo", "")).name if student.get("photo") else "Not added"
        ))


def clear_form():
    global selected_photo, editing_key
    editing_key = None
    roll_var.set("")
    name_var.set("")
    class_var.set("")
    photo_var.set("No photo selected")
    selected_photo = ""
    table.selection_remove(table.selection())


def select_student(event=None):
    global selected_photo, editing_key
    selection = table.selection()
    if not selection:
        return
    values = table.item(selection[0], "values")
    student = next((s for s in students if s["roll"] == values[0] and s["class"] == values[2]), None)
    if student:
        roll_var.set(student["roll"])
        name_var.set(student["name"])
        class_var.set(student["class"])
        editing_key = (student["roll"], student["class"])
        selected_photo = student.get("photo", "")
        photo_var.set(Path(selected_photo).name if selected_photo else "No photo selected")


def choose_photo():
    global selected_photo
    path = filedialog.askopenfilename(
        title="Select student uniform photo",
        filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp")]
    )
    if path:
        selected_photo = path
        photo_var.set(Path(path).name)


def save_student():
    roll = roll_var.get().strip()
    name = name_var.get().strip()
    student_class = class_var.get().strip()
    if not roll or not name or not student_class:
        messagebox.showwarning("Missing details", "Enter roll number, student name and class.")
        return

    duplicate = next((
        s for s in students
        if s["roll"] == roll and s["class"] == student_class
        and (editing_key is None or (s["roll"], s["class"]) != editing_key)
    ), None)
    if duplicate:
        messagebox.showwarning("Duplicate record", "This roll number already exists in this class.")
        return

    record = {"roll": roll, "name": name, "class": student_class, "photo": selected_photo}
    if editing_key:
        original = next((s for s in students if (s["roll"], s["class"]) == editing_key), None)
        if original:
            original.update(record)
        else:
            students.append(record)
    else:
        students.append(record)
    save_students()
    refresh_list()
    clear_form()
    status_var.set("Student record saved.")

def delete_student():
    selection = table.selection()
    if not selection:
        messagebox.showinfo("Select student", "Choose a student record first.")
        return
    values = table.item(selection[0], "values")
    target = next((s for s in students if s["roll"] == values[0] and s["class"] == values[2]), None)
    if target and messagebox.askyesno("Confirm delete", f"Delete {target['name']}'s record?"):
        students.remove(target)
        save_students()
        refresh_list()
        clear_form()
        status_var.set("Student record deleted.")


def check_uniform():
    selection = table.selection()
    if not selection:
        messagebox.showinfo("Select student", "Choose a student before checking a uniform photo.")
        return
    if not selected_photo:
        choose_photo()
        if not selected_photo:
            return

    if not MODEL_FILE.exists():
        values = table.item(selection[0], "values")
        student = next((s for s in students if s["roll"] == values[0] and s["class"] == values[2]), None)
        if student:
            student["photo"] = selected_photo
            save_students()
            refresh_list()
        messagebox.showinfo(
            "AI training pending",
            "The photo is saved to this student record. Uniform detection will be available after the AI model is trained."
        )
        return

    try:
        from ultralytics import YOLO
        model = YOLO(str(MODEL_FILE))
        result = model.predict(selected_photo, conf=0.35, verbose=False)[0]
        found = {}
        if result.boxes is not None:
            for box in result.boxes:
                class_id = int(box.cls[0])
                found[result.names[class_id]] = max(
                    found.get(result.names[class_id], 0), float(box.conf[0])
                )
        if found:
            details = "\n".join(f"{label}: {confidence:.0%}" for label, confidence in sorted(found.items()))
            messagebox.showinfo("Uniform detection results", details)
        else:
            messagebox.showinfo("Uniform detection results", "No uniform items detected. Please review the photo.")
    except Exception as error:
        messagebox.showerror("Detection error", str(error))


root = tk.Tk()
root.title("UNIFORMO AI")
root.geometry("820x560")
root.minsize(760, 500)

title = tk.Label(root, text="UNIFORMO", font=("Arial", 24, "bold"))
title.pack(pady=(16, 0))
tk.Label(root, text="Student Records & Uniform Monitoring", font=("Arial", 11)).pack(pady=(0, 14))

form = ttk.LabelFrame(root, text="Student details", padding=12)
form.pack(fill="x", padx=18)

roll_var = tk.StringVar()
name_var = tk.StringVar()
class_var = tk.StringVar()
photo_var = tk.StringVar(value="No photo selected")

ttk.Label(form, text="Roll number").grid(row=0, column=0, sticky="w", padx=5, pady=5)
ttk.Entry(form, textvariable=roll_var, width=20).grid(row=0, column=1, padx=5, pady=5)
ttk.Label(form, text="Student name").grid(row=0, column=2, sticky="w", padx=5, pady=5)
ttk.Entry(form, textvariable=name_var, width=28).grid(row=0, column=3, padx=5, pady=5)
ttk.Label(form, text="Class").grid(row=1, column=0, sticky="w", padx=5, pady=5)
ttk.Entry(form, textvariable=class_var, width=20).grid(row=1, column=1, padx=5, pady=5)
ttk.Button(form, text="Choose photo", command=choose_photo).grid(row=1, column=2, padx=5, pady=5, sticky="e")
ttk.Label(form, textvariable=photo_var).grid(row=1, column=3, sticky="w", padx=5, pady=5)

actions = ttk.Frame(root)
actions.pack(fill="x", padx=18, pady=10)
ttk.Button(actions, text="Save / Update", command=save_student).pack(side="left", padx=4)
ttk.Button(actions, text="New / Clear", command=clear_form).pack(side="left", padx=4)
ttk.Button(actions, text="Delete", command=delete_student).pack(side="left", padx=4)
ttk.Button(actions, text="Check Uniform", command=check_uniform).pack(side="right", padx=4)

records = ttk.LabelFrame(root, text="Registered students", padding=10)
records.pack(fill="both", expand=True, padx=18, pady=(0, 12))

columns = ("roll", "name", "class", "photo")
table = ttk.Treeview(records, columns=columns, show="headings", height=12)
for column, heading, width in (
    ("roll", "Roll number", 120), ("name", "Student name", 260),
    ("class", "Class", 120), ("photo", "Uniform photo", 220)
):
    table.heading(column, text=heading)
    table.column(column, width=width, anchor="w")
table.pack(fill="both", expand=True)
table.bind("<<TreeviewSelect>>", select_student)

status_var = tk.StringVar(value="Ready. AI model training is postponed.")
ttk.Label(root, textvariable=status_var, anchor="w").pack(fill="x", padx=20, pady=(0, 10))

refresh_list()
root.mainloop()
