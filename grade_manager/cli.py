"""Command-line interface for the Student Grade Management System."""

import argparse
import sys

from .database import DatabaseManager, DatabaseError
from .models import ValidationError
from .grading import calculate_average, assign_letter_grade

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False

try:
    import colorama
    colorama.init()
except ImportError:
    pass

DEFAULT_DB = "grades.db"


def build_parser():
    parser = argparse.ArgumentParser(
        prog="grade_manager",
        description="Manage student grades: record marks, calculate averages, generate reports.",
    )
    parser.add_argument(
        "--db", default=DEFAULT_DB, help="Path to the SQLite database file (default: grades.db)"
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # add-student
    add_s = subparsers.add_parser("add-student", help="Register a new student")
    add_s.add_argument("--name", required=True, help="Student's full name")
    add_s.add_argument("--id", required=True, dest="student_id", help="Unique student ID")

    # add-grade
    add_g = subparsers.add_parser("add-grade", help="Record a grade for a student")
    add_g.add_argument("--student-id", required=True, help="ID of the student")
    add_g.add_argument("--subject", required=True, help="Subject name")
    add_g.add_argument("--score", required=True, help="Score out of 100")

    # report
    rep = subparsers.add_parser("report", help="Print a full performance report for a student")
    rep.add_argument("--student-id", required=True, help="ID of the student")

    # list
    subparsers.add_parser("list", help="List all students with their GPA and letter grade")

    # delete
    del_p = subparsers.add_parser("delete", help="Delete a student and all their grades")
    del_p.add_argument("--student-id", required=True, help="ID of the student to delete")
    del_p.add_argument("--yes", action="store_true", help="Skip confirmation prompt")

    return parser


def cmd_add_student(db, args):
    student = db.add_student(student_id=args.student_id, name=args.name)
    print(f"Registered student {student.student_id}: {student.name}")


def cmd_add_grade(db, args):
    grade = db.add_grade(student_id=args.student_id, subject=args.subject, score=args.score)
    print(f"Recorded grade: {grade.student_id} - {grade.subject}: {grade.score:.1f}")


def cmd_report(db, args):
    student = db.get_student(args.student_id)
    if student is None:
        raise DatabaseError(f"Student with id '{args.student_id}' not found")

    grades = db.get_grades_for_student(args.student_id)
    scores = [g.score for g in grades]
    average = calculate_average(scores)
    letter = assign_letter_grade(average)

    if RICH_AVAILABLE:
        console = Console()
        table = Table(title=f"Grades for {student.name} ({student.student_id})")
        table.add_column("Subject", style="yellow")
        table.add_column("Score", justify="right", style="green")
        if grades:
            for g in grades:
                table.add_row(g.subject, f"{g.score:.1f}")
        else:
            table.add_row("(no grades recorded)", "-")

        summary = (
            f"Average: {average:.2f}\nLetter Grade: {letter}"
            if average is not None
            else "Average: N/A\nLetter Grade: N/A"
        )
        console.print(table)
        console.print(Panel(summary, title="Summary", border_style="cyan"))
    else:
        print(f"\nGrades for {student.name} ({student.student_id})")
        if grades:
            for g in grades:
                print(f"  {g.subject:<15} {g.score:.1f}")
        else:
            print("  (no grades recorded)")
        if average is not None:
            print(f"\nAverage: {average:.2f}")
            print(f"Letter Grade: {letter}")
        else:
            print("\nAverage: N/A")
            print("Letter Grade: N/A")


def cmd_list(db, args):
    students = db.get_all_students()
    if not students:
        print("No students registered yet.")
        return

    rows = []
    for s in students:
        grades = db.get_grades_for_student(s.student_id)
        scores = [g.score for g in grades]
        average = calculate_average(scores)
        letter = assign_letter_grade(average)
        rows.append((s.student_id, s.name, average, letter))

    if RICH_AVAILABLE:
        console = Console()
        table = Table(title="Students")
        table.add_column("ID", style="cyan")
        table.add_column("Name", style="magenta")
        table.add_column("Average", justify="right", style="green")
        table.add_column("Grade", style="yellow")
        for student_id, name, average, letter in rows:
            avg_str = f"{average:.2f}" if average is not None else "N/A"
            letter_str = letter if letter is not None else "N/A"
            table.add_row(student_id, name, avg_str, letter_str)
        console.print(table)
    else:
        print(f"{'ID':<10}{'Name':<20}{'Average':<10}Grade")
        for student_id, name, average, letter in rows:
            avg_str = f"{average:.2f}" if average is not None else "N/A"
            letter_str = letter if letter is not None else "N/A"
            print(f"{student_id:<10}{name:<20}{avg_str:<10}{letter_str}")


def cmd_delete(db, args):
    if not args.yes:
        confirm = input(
            f"Are you sure you want to delete student '{args.student_id}' and all their grades? [y/N]: "
        )
        if confirm.strip().lower() != "y":
            print("Cancelled.")
            return
    db.delete_student(args.student_id)
    print(f"Deleted student '{args.student_id}' and all associated grades")


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    db = DatabaseManager(args.db)

    commands = {
        "add-student": cmd_add_student,
        "add-grade": cmd_add_grade,
        "report": cmd_report,
        "list": cmd_list,
        "delete": cmd_delete,
    }

    try:
        commands[args.command](db, args)
    except (ValidationError, DatabaseError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nCancelled.")
        sys.exit(1)


if __name__ == "__main__":
    main()
