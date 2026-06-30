"""Unit tests for the DatabaseManager (SQLite) layer."""

import unittest
import tempfile
import shutil
from pathlib import Path

from grade_manager.database import DatabaseManager, DatabaseError
from grade_manager.models import ValidationError


class TestDatabaseManager(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.db_path = Path(self.tmpdir) / "test_grades.db"
        self.db = DatabaseManager(self.db_path)

    def tearDown(self):
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_add_and_get_student(self):
        student = self.db.add_student("S001", "Alice")
        self.assertEqual(student.student_id, "S001")
        self.assertEqual(student.name, "Alice")

        fetched = self.db.get_student("S001")
        self.assertIsNotNone(fetched)
        self.assertEqual(fetched.name, "Alice")

    def test_duplicate_student_id_raises(self):
        self.db.add_student("S001", "Alice")
        with self.assertRaises(DatabaseError):
            self.db.add_student("S001", "Bob")

    def test_add_grade_for_non_existent_student(self):
        with self.assertRaises(DatabaseError):
            self.db.add_grade(student_id="S999", subject="Math", score=80)

    def test_add_grade_invalid_score(self):
        self.db.add_student("S001", "Alice")
        with self.assertRaises(ValidationError):
            self.db.add_grade(student_id="S001", subject="Math", score=150)
        with self.assertRaises(ValidationError):
            self.db.add_grade(student_id="S001", subject="Math", score=-10)

    def test_get_grades_for_student(self):
        self.db.add_student("S001", "Alice")
        self.db.add_grade(student_id="S001", subject="Math", score=90)
        self.db.add_grade(student_id="S001", subject="Science", score=85)

        grades = self.db.get_grades_for_student("S001")
        self.assertEqual(len(grades), 2)
        subjects = {g.subject for g in grades}
        self.assertEqual(subjects, {"Math", "Science"})

    def test_report_for_student_with_no_grades(self):
        self.db.add_student("S001", "Alice")
        grades = self.db.get_grades_for_student("S001")
        self.assertEqual(grades, [])

    def test_delete_student_removes_grades(self):
        self.db.add_student("S001", "Alice")
        self.db.add_grade(student_id="S001", subject="Math", score=90)
        self.db.delete_student("S001")

        self.assertIsNone(self.db.get_student("S001"))
        self.assertEqual(self.db.get_grades_for_student("S001"), [])

    def test_delete_non_existent_student_raises(self):
        with self.assertRaises(DatabaseError):
            self.db.delete_student("S999")

    def test_get_all_students(self):
        self.db.add_student("S001", "Alice")
        self.db.add_student("S002", "Bob")
        students = self.db.get_all_students()
        self.assertEqual(len(students), 2)
        ids = {s.student_id for s in students}
        self.assertEqual(ids, {"S001", "S002"})


if __name__ == "__main__":
    unittest.main()
