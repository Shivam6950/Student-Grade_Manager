"""Unit tests for grading logic: calculate_average and assign_letter_grade."""

import unittest

from grade_manager.grading import calculate_average, assign_letter_grade


class TestGrading(unittest.TestCase):
    def test_average_of_empty_list(self):
        self.assertIsNone(calculate_average([]))

    def test_average_basic(self):
        self.assertEqual(calculate_average([80, 90, 100]), 90.0)

    def test_average_out_of_range_raises(self):
        with self.assertRaises(ValueError):
            calculate_average([50, 150])
        with self.assertRaises(ValueError):
            calculate_average([-5, 60])

    def test_letter_grade_boundaries(self):
        # Just below A cutoff
        self.assertEqual(assign_letter_grade(89.9), "B")
        # Exactly at A cutoff
        self.assertEqual(assign_letter_grade(90.0), "A")
        # Just below B cutoff
        self.assertEqual(assign_letter_grade(79.9), "C")
        self.assertEqual(assign_letter_grade(80.0), "B")
        # Just below C cutoff
        self.assertEqual(assign_letter_grade(69.9), "D")
        self.assertEqual(assign_letter_grade(70.0), "C")
        # Just below D cutoff
        self.assertEqual(assign_letter_grade(59.9), "F")
        self.assertEqual(assign_letter_grade(60.0), "D")

    def test_letter_grade_extremes(self):
        self.assertEqual(assign_letter_grade(100), "A")
        self.assertEqual(assign_letter_grade(0), "F")

    def test_letter_grade_none_average(self):
        self.assertIsNone(assign_letter_grade(None))

    def test_letter_grade_out_of_range_raises(self):
        with self.assertRaises(ValueError):
            assign_letter_grade(105)
        with self.assertRaises(ValueError):
            assign_letter_grade(-1)


if __name__ == "__main__":
    unittest.main()
