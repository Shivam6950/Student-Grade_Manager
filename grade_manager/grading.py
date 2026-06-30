"""Grading logic: average calculation and letter-grade assignment."""

import statistics


def calculate_average(scores: list) -> float:
    """Return the mean of a list of scores.

    Returns None if the list is empty.
    Raises ValueError if any score is outside the 0-100 range.
    """
    if not scores:
        return None

    for s in scores:
        if not (0 <= s <= 100):
            raise ValueError(f"Score out of range (0-100): {s}")

    return round(statistics.mean(scores), 2)


def assign_letter_grade(average: float) -> str:
    """Map a numeric average to a letter grade.

    A: 90-100, B: 80-89.99, C: 70-79.99, D: 60-69.99, F: <60
    Returns None if average is None (no grades recorded).
    Raises ValueError if average is outside 0-100.
    """
    if average is None:
        return None

    if not (0 <= average <= 100):
        raise ValueError(f"Average out of range (0-100): {average}")

    if average >= 90:
        return "A"
    elif average >= 80:
        return "B"
    elif average >= 70:
        return "C"
    elif average >= 60:
        return "D"
    else:
        return "F"
