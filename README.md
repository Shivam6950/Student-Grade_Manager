# Student Grade Management System

A command-line application for teachers to register students, record marks,
automatically calculate grades, and generate per-student performance reports.
Data is stored in a local SQLite database via Python's built-in `sqlite3`
module — no external database server required.

## Features

- Register students and record subject scores
- Automatic letter-grade assignment (A/B/C/D/F) based on average score
- Per-student performance reports (all subjects, average, letter grade)
- A summary list of all students with GPA and letter grade
- Cascading delete: removing a student also removes all their grades
- Full input validation with clear, user-friendly error messages
- Full unit test coverage via `unittest`

## Project Structure

```
grade-manager/
├── main.py                    # Entry point
├── requirements.txt
├── README.md
├── grade_manager/
│   ├── __init__.py
│   ├── models.py                # Student / Grade dataclasses + validation
│   ├── database.py              # DatabaseManager: SQLite schema + CRUD
│   ├── grading.py                # calculate_average / assign_letter_grade
│   └── cli.py                    # argparse CLI wiring
└── tests/
    ├── __init__.py
    ├── test_grading.py
    └── test_database.py
```

## Installation

```bash
cd grade-manager
pip install -r requirements.txt
```

Requires Python 3.8+. The app works even without `rich`/`colorama`
installed — it falls back to a plain-text table.

## Usage

### Register a student

```bash
python main.py add-student --name "Alice" --id S001
```

```
Registered student S001: Alice
```

### Record a grade

```bash
python main.py add-grade --student-id S001 --subject Math --score 87
```

```
Recorded grade: S001 - Math: 87.0
```

### Generate a performance report

```bash
python main.py report --student-id S001
```

```
                Grades for Alice (S001)
┏━━━━━━━━━┳━━━━━━━┓
┃ Subject ┃ Score ┃
┡━━━━━━━━━╇━━━━━━━┩
│ Math    │ 87.0  │
│ Science │ 93.0  │
└─────────┴───────┘
╭─────────── Summary ───────────╮
│ Average: 90.00                │
│ Letter Grade: A                │
╰────────────────────────────────╯
```

### List all students

```bash
python main.py list
```

```
┏━━━━━━━┳━━━━━━━┳━━━━━━━━━┳━━━━━━━┓
┃ ID    ┃ Name  ┃ Average ┃ Grade ┃
┡━━━━━━━╇━━━━━━━╇━━━━━━━━━╇━━━━━━━┩
│ S001  │ Alice │ 90.00   │ A     │
│ S002  │ Bob   │ 65.00   │ D     │
└───────┴───────┴─────────┴───────┘
```

### Delete a student

```bash
python main.py delete --student-id S002
```

```
Are you sure you want to delete student 'S002' and all their grades? [y/N]: y
Deleted student 'S002' and all associated grades
```

Skip the confirmation prompt with `--yes`.

### Custom database file

By default data is stored in `grades.db` in the current directory. Use
`--db` to point at a different file:

```bash
python main.py --db classroom_2026.db list
```

## Grading Scale

| Average    | Letter Grade |
|------------|--------------|
| 90 – 100   | A            |
| 80 – 89.99 | B            |
| 70 – 79.99 | C            |
| 60 – 69.99 | D            |
| Below 60   | F            |

## Input Validation

- **Score** must be a number between 0 and 100
- **Student ID** must be unique and non-empty
- **Student name / subject** must be non-empty
- Adding a grade for a student that doesn't exist raises a clear error
- All errors exit with a non-zero status code instead of a raw stack trace

## Running Tests

```bash
python -m unittest discover tests/
```

```
Ran 16 tests in 0.19s

OK
```

Test coverage includes: letter-grade boundary values (89.9 → B, 90.0 → A),
average of an empty score list, duplicate student ID insertion, adding a
grade for a non-existent student, and report generation for a student with
no grades recorded yet.

## Git Workflow

This project was developed using short-lived feature branches and small,
frequent commits tied to each implementation milestone.

**Branch naming convention:** `<type>/<short-description>`, e.g.
- `feature/database-schema`
- `feature/grading-logic`
- `feature/cli-subcommands`
- `fix/letter-grade-boundary`
- `test/database-crud`

**Commit message convention** (Conventional Commits style):
```
feat: add DatabaseManager with init_db and student CRUD
feat: implement calculate_average and assign_letter_grade
feat: wire add-student and add-grade CLI subcommands
fix: correct letter grade boundary at 90.0
test: cover duplicate student id and missing-student grade insert
docs: add README usage examples and grading scale table
```

Each commit represents one logical change (schema, one feature, one bug
fix, or one test file) rather than large, mixed-purpose commits — this
keeps `git log` readable and makes it easy to bisect if a regression is
introduced later.

## Out of Scope

This project intentionally does not include:

- A web or GUI frontend
- Multi-teacher / role-based access
- Export to PDF or Excel
- Grading curves or weighted subjects

## License

MIT
