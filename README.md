# UNIFORMO AI

A desktop student-record and uniform-monitoring prototype built with Python's standard library and Tkinter.

## Current features

- Register, edit and delete student records.
- Prevent duplicate roll numbers within the same class.
- Store records in `students.csv`, which can be opened in spreadsheet software.
- Search records by roll number, student name or class.
- Attach a uniform photo reference to a student record.
- Scroll through the student list.
- Save changes through a temporary CSV file before replacing the main data file.

## Run

Install Python 3 and run:

```bash
python app.py
```

No third-party packages are required.

## Data storage

The application creates `students.csv` in the folder from which it is launched. Keep this file to preserve student records. Photo paths are stored in the CSV; the actual image files are not copied into the application folder.

## AI development

Automatic uniform detection and model training are postponed. The current photo button only saves a photo reference; it does not perform AI detection. Future AI development will follow the Python-only requirement and will not add third-party packages unless explicitly approved.
