# UNIFORMO AI

A Python-only student record and uniform monitoring application using the Python standard library and Tkinter.

## Current features

- Register, edit and delete student records.
- Prevent duplicate roll numbers within a class.
- Save student details locally in `students.csv`.
- Attach a uniform photo reference to a student record.
- Keep the uniform AI detection workflow ready for future development.

## Run

Install Python 3, then run:

```
python app.py
```

No third-party packages are required.

## Data storage

Student records are stored in a normal CSV spreadsheet file named `students.csv`. It can be opened with spreadsheet software or a text editor.

## AI development later

AI model training is postponed. The future AI work will be developed in Python without third-party packages, as requested. The current application stores student details and selected photo paths; it does not yet detect uniform items.
