"""Data models for the Student Grade Management System."""

from dataclasses import dataclass


class ValidationError(Exception):
    """Raised when input data fails validation."""
    pass


@dataclass
class Student:
    """Represents a registered student."""

    student_id: str
    name: str

    @staticmethod
    def validate(student_id, name):
        if not student_id or not str(student_id).strip():
            raise ValidationError("Student ID cannot be empty")
        if not name or not str(name).strip():
            raise ValidationError("Student name cannot be empty")
        return str(student_id).strip(), str(name).strip()


@dataclass
class Grade:
    """Represents a single subject score for a student."""

    student_id: str
    subject: str
    score: float
    recorded_at: str = ""

    @staticmethod
    def validate(student_id, subject, score):
        if not student_id or not str(student_id).strip():
            raise ValidationError("Student ID cannot be empty")
        if not subject or not str(subject).strip():
            raise ValidationError("Subject cannot be empty")
        try:
            score_f = float(score)
        except (TypeError, ValueError):
            raise ValidationError(f"Score must be a number, got: {score!r}")
        if not (0 <= score_f <= 100):
            raise ValidationError(f"Score must be between 0 and 100, got: {score_f}")
        return str(student_id).strip(), str(subject).strip(), score_f
