import csv
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

DATA_FILE = Path("students.csv")
FIELDNAMES = ["roll", "name", "class", "photo"]


def load_students():
    if not DATA_FILE.exists():
        return []
    try:
        with DATA_FILE.open("r", newline="", encoding="utf-8") as file:
            return list(csv.DictReader(file))
    except (OSError, csv.Error):
        messagebox.showerror("Data error", "students.csv could not be read.")
        return []


students = load_students()
selected_photo = ""
editing_key = None


def save_students():
    with DATA_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(students)


def refresh_list():
    for item in table.get_children():
        table.delete(item)
    for student in students:
        photo_name = Path(student.get("photo", "")).name if student.get("photo") else "Not added"
        table.insert("", "end", values=(
            student["roll"], student["name"], student["class"], photo_name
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
    student = next(
        (s for s in students if s["roll"] == values[0] and s["class"] == values[2]),
        None
    )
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
        filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp"), ("All files", "*.*")]
    )
    if path:
        selected_photo = path
        photo_var.set(Path(path).name)


def save_student():
    roll = roll_var.get().strip()
    name = name_var.get().strip()
    student_class = class_var.get().strip()

    if not roll or not name or not student_class:
        messagebox.showwarning(
            "Missing details",
            "Enter roll number, student name and class."
        )
        return

    duplicate = next((
        student for student in students
        if student["roll"] == roll
        and student["class"] == student_class
        and (editing_key is None or
             (student["roll"], student["class"]) != editing_key)
    ), None)

    if duplicate:
        messagebox.showwarning(
            "Duplicate record",
            "This roll number already exists in this class."
        )
        return

    record = {
        "roll": roll,
        "name": name,
        "class": student_class,
        "photo": selected_photo
    }

    if editing_key:
        original = next(
            (student for student in students
             if (student["roll"], student["class"]) == editing_key),
            None
        )
        if original:
            original.update(record)
        else:
            students.append(record)
    else:
        students.append(record)

    try:
        save_students()
    except OSError as error:
        messagebox.showerror("Save error", f"Could not save student records.\n{error}")
        return

    refresh_list()
    clear_form()
    status_var.set("Student record saved in students.csv.")


def delete_student():
    selection = table.selection()
    if not selection:
        messagebox.showinfo("Select student", "Choose a student record first.")
        return

    values = table.item(selection[0], "values")
    target = next(
        (student for student in students
         if student["roll"] == values[0] and student["class"] == values[2]),
        None
    )

    if target and messagebox.askyesno(
        "Confirm delete", f"Delete {target['name']}'s record?"
    ):
        students.remove(target)
        try:
            save_students()
        except OSError as error:
            messagebox.showerror("Save error", f"Could not update student records.\n{error}")
            students.append(target)
            return
        refresh_list()
        clear_form()
        status_var.set("Student record deleted.")


def check_uniform():
    selection = table.selection()
    if not selection:
        messagebox.showinfo(
            "Select student",
            "Choose a student before adding a uniform photo."
        )
        return

    if not selected_photo:
        choose_photo()
        if not selected_photo:
            return

    values = table.item(selection[0], "values")
    student = next(
        (item for item in students
         if item["roll"] == values[0] and item["class"] == values[2]),
        None
    )
    if not student:
        return

    student["photo"] = selected_photo
    try:
        save_students()
    except OSError as error:
        messagebox.showerror("Save error", f"Could not save the photo reference.\n{error}")
        return

    refresh_list()
    status_var.set(f"Uniform photo saved for {student['name']}. AI detection is planned for later.")
    messagebox.showinfo(
        "AI training postponed",
        "The photo reference has been saved to the student record. "
        "Uniform detection will be developed later using Python."
    )


root = tk.Tk()
root.title("UNIFORMO AI")
root.geometry("820x560")
root.minsize(760, 500)

title = tk.Label(root, text="UNIFORMO", font=("Arial", 24, "bold"))
title.pack(pady=(16, 0))
tk.Label(
    root, text="Student Records & Uniform Monitoring", font=("Arial", 11)
).pack(pady=(0, 14))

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
ttk.Button(form, text="Choose photo", command=choose_photo).grid(
    row=1, column=2, padx=5, pady=5, sticky="e"
)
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
    ("roll", "Roll number", 120),
    ("name", "Student name", 260),
    ("class", "Class", 120),
    ("photo", "Uniform photo", 220)
):
    table.heading(column, text=heading)
    table.column(column, width=width, anchor="w")
table.pack(fill="both", expand=True)
table.bind("<<TreeviewSelect>>", select_student)

status_var = tk.StringVar(value="Ready. AI model training is postponed.")
ttk.Label(root, textvariable=status_var, anchor="w").pack(
    fill="x", padx=20, pady=(0, 10)
)

refresh_list()
root.mainloop()
