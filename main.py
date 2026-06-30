#!/usr/bin/env python3
"""Entry point for the Student Grade Management System CLI.

Usage:
    python main.py add-student --name "Alice" --id S001
    python main.py add-grade --student-id S001 --subject Math --score 87
    python main.py report --student-id S001
    python main.py list
    python main.py delete --student-id S001
"""

from grade_manager.cli import main

if __name__ == "__main__":
    main()
