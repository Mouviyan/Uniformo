import csv
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

DATA_FILE = Path("students.csv")
TEMP_FILE = Path("students.tmp")
FIELDNAMES = ["roll", "name", "class", "photo"]

students = []
selected_photo = ""
editing_key = None


def load_students():
    if not DATA_FILE.exists():
        return []
    try:
        with DATA_FILE.open("r", newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames != FIELDNAMES:
                raise ValueError("The CSV columns do not match the expected format.")
            records = []
            for row in reader:
                if not row or not row.get("roll") or not row.get("name") or not row.get("class"):
                    continue
                records.append({
                    "roll": row["roll"].strip(),
                    "name": row["name"].strip(),
                    "class": row["class"].strip(),
                    "photo": (row.get("photo") or "").strip()
                })
            return records
    except (OSError, csv.Error, UnicodeError, ValueError) as error:
        messagebox.showerror("Data error", f"Could not read students.csv.\n{error}")
        return []


def save_students():
    try:
        with TEMP_FILE.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
            writer.writeheader()
            writer.writerows(students)
        TEMP_FILE.replace(DATA_FILE)
        return True
    except OSError as error:
        messagebox.showerror("Save error", f"Could not save student records.\n{error}")
        if TEMP_FILE.exists():
            try:
                TEMP_FILE.unlink()
            except OSError:
                pass
        return False


def refresh_list():
    for item in table.get_children():
        table.delete(item)

    query = search_var.get().strip().casefold()
    visible = 0
    for student in students:
        searchable = " ".join((
            student["roll"], student["name"], student["class"]
        )).casefold()
        if query and query not in searchable:
            continue

        photo_name = Path(student["photo"]).name if student["photo"] else "Not added"
        table.insert("", "end", values=(
            student["roll"], student["name"], student["class"], photo_name
        ))
        visible += 1

    count_var.set(f"Showing {visible} of {len(students)} student(s)")


def clear_form():
    global selected_photo, editing_key
    editing_key = None
    selected_photo = ""
    roll_var.set("")
    name_var.set("")
    class_var.set("")
    photo_var.set("No photo selected")
    if table.selection():
        table.selection_remove(table.selection())
    status_var.set("Ready for a new student record.")


def select_student(event=None):
    global selected_photo, editing_key
    selection = table.selection()
    if not selection:
        return

    values = table.item(selection[0], "values")
    student = next(
        (item for item in students
         if item["roll"] == values[0] and item["class"] == values[2]),
        None
    )
    if student:
        roll_var.set(student["roll"])
        name_var.set(student["name"])
        class_var.set(student["class"])
        editing_key = (student["roll"], student["class"])
        selected_photo = student["photo"]
        photo_var.set(Path(selected_photo).name if selected_photo else "No photo selected")
        status_var.set(f"Selected: {student['name']}")


def choose_photo():
    global selected_photo
    path = filedialog.askopenfilename(
        title="Select student uniform photo",
        filetypes=[
            ("Image files", "*.jpg *.jpeg *.png *.bmp"),
            ("All files", "*.*")
        ]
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
        item for item in students
        if item["roll"].casefold() == roll.casefold()
        and item["class"].casefold() == student_class.casefold()
        and (editing_key is None or
             (item["roll"], item["class"]) != editing_key)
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

    original = None
    if editing_key:
        original = next(
            (item for item in students
             if (item["roll"], item["class"]) == editing_key),
            None
        )

    if original:
        old_record = original.copy()
        original.update(record)
    else:
        old_record = None
        students.append(record)

    if not save_students():
        if original and old_record:
            original.update(old_record)
        elif record in students:
            students.remove(record)
        return

    refresh_list()
    clear_form()
    status_var.set("Student record saved successfully.")


def delete_student():
    selection = table.selection()
    if not selection:
        messagebox.showinfo("Select student", "Choose a student record first.")
        return

    values = table.item(selection[0], "values")
    target = next(
        (item for item in students
         if item["roll"] == values[0] and item["class"] == values[2]),
        None
    )

    if not target:
        return

    if not messagebox.askyesno("Confirm delete", f"Delete {target['name']}'s record?"):
        return

    students.remove(target)
    if not save_students():
        students.append(target)
        return

    refresh_list()
    clear_form()
    status_var.set("Student record deleted.")


def save_uniform_photo():
    selection = table.selection()
    if not selection:
        messagebox.showinfo("Select student", "Choose a student first.")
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

    old_photo = student["photo"]
    student["photo"] = selected_photo
    if not save_students():
        student["photo"] = old_photo
        return

    refresh_list()
    status_var.set(f"Photo reference saved for {student['name']}.")
    messagebox.showinfo(
        "AI training postponed",
        "The uniform photo reference is saved. Automatic uniform detection "
        "will be added after the AI model is developed."
    )


root = tk.Tk()
root.title("UNIFORMO AI")
root.geometry("900x620")
root.minsize(780, 540)

title = tk.Label(root, text="UNIFORMO", font=("Arial", 25, "bold"))
title.pack(pady=(14, 0))
tk.Label(
    root,
    text="Student Records & Uniform Monitoring",
    font=("Arial", 11)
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
ttk.Label(form, textvariable=photo_var).grid(
    row=1, column=3, sticky="w", padx=5, pady=5
)

actions = ttk.Frame(root)
actions.pack(fill="x", padx=18, pady=10)
ttk.Button(actions, text="Save / Update", command=save_student).pack(side="left", padx=4)
ttk.Button(actions, text="New / Clear", command=clear_form).pack(side="left", padx=4)
ttk.Button(actions, text="Delete", command=delete_student).pack(side="left", padx=4)
ttk.Button(
    actions, text="Save Uniform Photo (AI pending)",
    command=save_uniform_photo
).pack(side="right", padx=4)

records = ttk.LabelFrame(root, text="Registered students", padding=10)
records.pack(fill="both", expand=True, padx=18, pady=(0, 12))

search_bar = ttk.Frame(records)
search_bar.pack(fill="x", pady=(0, 8))
ttk.Label(search_bar, text="Search:").pack(side="left", padx=(0, 6))
search_var = tk.StringVar()
search_entry = ttk.Entry(search_bar, textvariable=search_var, width=32)
search_entry.pack(side="left")
search_var.trace_add("write", lambda *_: refresh_list())
count_var = tk.StringVar(value="0 students")
ttk.Label(search_bar, textvariable=count_var).pack(side="right")

table_frame = ttk.Frame(records)
table_frame.pack(fill="both", expand=True)

columns = ("roll", "name", "class", "photo")
table = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)
for column, heading, width in (
    ("roll", "Roll number", 130),
    ("name", "Student name", 280),
    ("class", "Class", 130),
    ("photo", "Uniform photo", 250)
):
    table.heading(column, text=heading)
    table.column(column, width=width, anchor="w")

vertical_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=table.yview)
horizontal_scroll = ttk.Scrollbar(table_frame, orient="horizontal", command=table.xview)
table.configure(
    yscrollcommand=vertical_scroll.set,
    xscrollcommand=horizontal_scroll.set
)
table.grid(row=0, column=0, sticky="nsew")
vertical_scroll.grid(row=0, column=1, sticky="ns")
horizontal_scroll.grid(row=1, column=0, sticky="ew")
table_frame.rowconfigure(0, weight=1)
table_frame.columnconfigure(0, weight=1)
table.bind("<<TreeviewSelect>>", select_student)

status_var = tk.StringVar(value="Loading student records...")
ttk.Label(root, textvariable=status_var, anchor="w").pack(
    fill="x", padx=20, pady=(0, 10)
)

students = load_students()
refresh_list()
status_var.set("Ready. AI model training is postponed.")
root.mainloop()
