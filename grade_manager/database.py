"""SQLite-backed database layer for students and grades."""

import sqlite3
from pathlib import Path
from datetime import datetime

from .models import Student, Grade, ValidationError


class DatabaseError(Exception):
    """Raised for database-level problems (duplicate ids, missing records, etc.)."""
    pass


class DatabaseManager:
    """Manages the SQLite database for students and grades."""

    def __init__(self, db_path="grades.db"):
        self.db_path = Path(db_path)
        self.init_db()

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON")
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self):
        """Create the students and grades tables if they don't already exist."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True) if str(self.db_path.parent) != "." else None
        try:
            with self._connect() as conn:
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS students (
                        student_id TEXT PRIMARY KEY,
                        name TEXT NOT NULL
                    )
                    """
                )
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS grades (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        student_id TEXT NOT NULL,
                        subject TEXT NOT NULL,
                        score REAL NOT NULL,
                        recorded_at TEXT NOT NULL,
                        FOREIGN KEY (student_id) REFERENCES students (student_id)
                            ON DELETE CASCADE
                    )
                    """
                )
                conn.commit()
        except sqlite3.OperationalError as e:
            raise DatabaseError(f"Could not initialize database: {e}")

    # ---------- Students ----------

    def add_student(self, student_id, name):
        """Register a new student. Raises DatabaseError on duplicate id or bad input."""
        student_id, name = Student.validate(student_id, name)
        try:
            with self._connect() as conn:
                conn.execute(
                    "INSERT INTO students (student_id, name) VALUES (?, ?)",
                    (student_id, name),
                )
                conn.commit()
        except sqlite3.IntegrityError:
            raise DatabaseError(f"Student with id '{student_id}' already exists")
        except sqlite3.OperationalError as e:
            raise DatabaseError(f"Database error while adding student: {e}")

        return Student(student_id=student_id, name=name)

    def get_student(self, student_id):
        """Return a Student or None if not found."""
        try:
            with self._connect() as conn:
                row = conn.execute(
                    "SELECT * FROM students WHERE student_id = ?", (student_id,)
                ).fetchone()
        except sqlite3.OperationalError as e:
            raise DatabaseError(f"Database error while fetching student: {e}")

        if row is None:
            return None
        return Student(student_id=row["student_id"], name=row["name"])

    def get_all_students(self):
        """Return a list of all Student records."""
        try:
            with self._connect() as conn:
                rows = conn.execute("SELECT * FROM students ORDER BY student_id").fetchall()
        except sqlite3.OperationalError as e:
            raise DatabaseError(f"Database error while fetching students: {e}")

        return [Student(student_id=r["student_id"], name=r["name"]) for r in rows]

    def delete_student(self, student_id):
        """Delete a student and all their grades. Raises DatabaseError if not found."""
        if self.get_student(student_id) is None:
            raise DatabaseError(f"Student with id '{student_id}' not found")

        try:
            with self._connect() as conn:
                conn.execute("DELETE FROM grades WHERE student_id = ?", (student_id,))
                conn.execute("DELETE FROM students WHERE student_id = ?", (student_id,))
                conn.commit()
        except sqlite3.OperationalError as e:
            raise DatabaseError(f"Database error while deleting student: {e}")

        return True

    # ---------- Grades ----------

    def add_grade(self, student_id, subject, score):
        """Record a grade for an existing student.

        Raises DatabaseError if the student doesn't exist, or ValidationError
        on bad input (handled before hitting the DB).
        """
        student_id, subject, score_f = Grade.validate(student_id, subject, score)

        if self.get_student(student_id) is None:
            raise DatabaseError(f"Cannot add grade: student '{student_id}' does not exist")

        recorded_at = datetime.now().isoformat(timespec="seconds")
        try:
            with self._connect() as conn:
                conn.execute(
                    "INSERT INTO grades (student_id, subject, score, recorded_at) VALUES (?, ?, ?, ?)",
                    (student_id, subject, score_f, recorded_at),
                )
                conn.commit()
        except sqlite3.OperationalError as e:
            raise DatabaseError(f"Database error while adding grade: {e}")

        return Grade(student_id=student_id, subject=subject, score=score_f, recorded_at=recorded_at)

    def get_grades_for_student(self, student_id):
        """Return a list of Grade records for a given student."""
        try:
            with self._connect() as conn:
                rows = conn.execute(
                    "SELECT * FROM grades WHERE student_id = ? ORDER BY subject", (student_id,)
                ).fetchall()
        except sqlite3.OperationalError as e:
            raise DatabaseError(f"Database error while fetching grades: {e}")

        return [
            Grade(student_id=r["student_id"], subject=r["subject"], score=r["score"], recorded_at=r["recorded_at"])
            for r in rows
        ]
