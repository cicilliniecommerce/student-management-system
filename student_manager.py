"""Student Management System. Lab 3 version.

A command-line app with a menu, input checking, marks,
update, status changes and delete.
"""

import json
from datetime import date, datetime
from pathlib import Path
from statistics import mean

DATA_FILE = Path(__file__).resolve().parent / "data" / "students.json"
STATUSES = ["Applied", "Enrolled", "Graduated"]
COURSES = ["Software Development", "Data Science", "Cyber Security"]

def average(marks: dict[str, int]) -> float | None:
    """Return the average mark, or None if there are no marks yet."""
    if not marks:
        return None
    return round(mean(marks.values()), 1)

def describe_start(start_date: str, today: date) -> str:
    """Return how long ago the course started, or how soon it starts."""
    try:
        days = (date.fromisoformat(start_date) - today).days
    except ValueError:
        return "unknown date"
    if days > 0:
        return f"starts in {days} days"
    return f"{-days / 365.25:.1f} years"

def load_students(path: Path) -> list[dict]:
    """Return the students saved in the JSON file, or an empty list."""
    try:
        with open(path, encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        print(f"Warning: {path.name} is damaged, so the list starts empty.")
        return []

def save_students(path: Path, students: list[dict]) -> None:
    """Save every student to the JSON file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as file:
        json.dump(students, file, indent=2)

def next_id(students: list[dict]) -> int:
    """Return an ID one higher than the highest in use."""
    return max((student["id"] for student in students), default=0) + 1

def grade_band(mark: float | None) -> str:
    """Return the grade band for an average mark."""
    if mark is None:
        return "No marks"
    if mark >= 70:
        return "Distinction"
    if mark >= 60:
        return "Merit"
    if mark >= 50:
        return "Pass"
    return "Fail"

def parse_mark(text: str) -> int:
    """Return a whole-number mark from 0 to 100, or raise ValueError."""
    try:
        mark = int(text)
    except ValueError:
        raise ValueError("The mark must be a whole number.") from None
    if not 0 <= mark <= 100:
        raise ValueError("The mark must be from 0 to 100.")
    return mark

def parse_text(text: str) -> str:
    """Return non-empty text, or raise ValueError."""
    cleaned = text.strip()
    if not cleaned:
        raise ValueError("This cannot be empty.")
    return cleaned

def parse_email(text: str) -> str:
    """Return a plausible email, or raise ValueError."""
    cleaned = text.strip()
    if not cleaned:
        raise ValueError("Email cannot be empty.")
    if "@" not in cleaned or "." not in cleaned.split("@")[-1]:
        raise ValueError("Email must contain @ and a domain.")
    return cleaned

def parse_choice(text: str, choices: list[str]) -> str:
    """Return a matching choice (case-insensitive), or raise ValueError."""
    cleaned = text.strip()
    for choice in choices:
        if cleaned.lower() == choice.lower():
            return choice
    raise ValueError(f"Choose one of: {', '.join(choices)}")

def parse_date(text: str) -> str:
    """Return a valid YYYY-MM-DD date, or raise ValueError."""
    try:
        datetime.strptime(text.strip(), "%Y-%m-%d")
        return text.strip()
    except ValueError:
        raise ValueError("Date must be in YYYY-MM-DD form.") from None

def ask(prompt: str, parse, *args):
    """Keep asking until parse accepts the answer, then return it."""
    while True:
        try:
            return parse(input(prompt), *args)
        except ValueError as error:
            print(f"  {error} Please try again.")

def find_student(students: list[dict], student_id: int) -> dict | None:
    """Return the student with this ID, or None if there is no such student."""
    for student in students:
        if student["id"] == student_id:
            return student
    return None

def ask_for_student(students: list[dict]) -> dict | None:
    """Ask for a student ID and return the student, or None."""
    while True:
        text = input("Student ID: ").strip()
        try:
            student_id = int(text)
        except ValueError:
            print("  ID must be a whole number. Please try again.")
            continue
        student = find_student(students, student_id)
        if student is None:
            print(f"  No student with ID {student_id}.")
            return None
        return student

def show_students(students: list[dict], today: date) -> None:
    """Print the students as a table, or a message if there are none."""
    if not students:
        print("No students to show.")
        return
    print(
        f"{'ID':<4}{'Name':<20}{'Course':<22}{'Status':<10}"
        f"{'Average':<9}{'Grade':<13}{'Studying for'}"
    )
    for student in students:
        mark = average(student.get("marks", {}))
        shown = "-" if mark is None else mark
        print(
            f"{student['id']:<4}{student['name']:<20}"
            f"{student['course']:<22}{student['status']:<10}"
            f"{shown:<9}{grade_band(mark):<13}"
            f"{describe_start(student['start_date'], today)}"
        )

def view_students(students: list[dict]) -> None:
    """Show all students."""
    show_students(students, date.today())

def add_student(students: list[dict]) -> None:
    """Ask for a new student's details (with checking) and save them."""
    student = {
        "id": next_id(students),
        "name": ask("Name: ", parse_text),
        "email": ask("Email: ", parse_email),
        "course": ask("Course: ", parse_choice, COURSES),
        "start_date": ask("Start date (YYYY-MM-DD): ", parse_date),
        "status": "Applied",
        "marks": {},
        "phone": ask("Phone: ", parse_text),
    }
    students.append(student)
    save_students(DATA_FILE, students)
    print(f"Added {student['name']} with ID {student['id']}.")

def record_mark(students: list[dict]) -> None:
    """Record a module mark for a student, replacing any earlier mark."""
    student = ask_for_student(students)
    if student is None:
        return
    module = ask("Module: ", parse_text)
    student["marks"][module] = ask("Mark (0-100): ", parse_mark)
    save_students(DATA_FILE, students)
    print(f"Recorded {module} for {student['name']}.")
    for name, mark in student["marks"].items():
        print(f"  {name}: {mark}")

def advance_status(students: list[dict]) -> None:
    """Move a student on: Applied, then Enrolled, then Graduated."""
    student = ask_for_student(students)
    if student is None:
        return
    try:
        position = STATUSES.index(student["status"])
    except ValueError:
        print(f"{student['name']} has status '{student['status']}' which is not in the normal flow.")
        return
    if position == len(STATUSES) - 1:
        print(f"{student['name']} is already {student['status']}.")
        return
    student["status"] = STATUSES[position + 1]
    save_students(DATA_FILE, students)
    print(f"{student['name']} is now {student['status']}.")

def delete_student(students: list[dict]) -> None:
    """Delete a student after confirmation."""
    student = ask_for_student(students)
    if student is None:
        return
    confirm = input(f"Delete {student['name']}? Type yes to confirm: ").strip().lower()
    if confirm == "yes":
        students.remove(student)
        save_students(DATA_FILE, students)
        print(f"Deleted {student['name']}.")
    else:
        print("Not deleted.")

def total_number_of_students(students: list[dict]) -> None:
    """Print the total number of students."""
    print(f"Total number of students: {len(students)}")

def update_student(students: list[dict]) -> None:
    """Update a student's details. Press Enter to keep the current value."""
    student = ask_for_student(students)
    if student is None:
        return
    print("Press Enter to keep the current value.")
    name = input(f"Name [{student['name']}]: ").strip()
    if name:
        student["name"] = parse_text(name)
    email = input(f"Email [{student['email']}]: ").strip()
    if email:
        student["email"] = parse_email(email)
    course = input(f"Course [{student['course']}]: ").strip()
    if course:
        student["course"] = parse_choice(course, COURSES)
    start = input(f"Start date [{student['start_date']}]: ").strip()
    if start:
        student["start_date"] = parse_date(start)
    phone = input(f"Phone [{student.get('phone', '')}]: ").strip()
    if phone:
        student["phone"] = parse_text(phone)
    save_students(DATA_FILE, students)
    print(f"Updated {student['name']}.")

def main() -> None:
    """Show the menu until the user chooses to quit."""
    students = load_students(DATA_FILE)
    while True:
        print("\n=== Student Management System ===")
        print("1. Add a student     2. View students   3. Record a mark")
        print("4. Update details    5. Next status     6. Delete a student")
        print("7. Total number of students             8. Quit")
        choice = input("Choose an option: ").strip()
        if choice == "1":
            add_student(students)
        elif choice == "2":
            view_students(students)
        elif choice == "3":
            record_mark(students)
        elif choice == "4":
            update_student(students)
        elif choice == "5":
            advance_status(students)
        elif choice == "6":
            delete_student(students)
        elif choice == "7":
            total_number_of_students(students)
        elif choice == "8":
            print("Goodbye.")
            break
        else:
            print("  Please choose a number from 1 to 8.")

if __name__ == "__main__":
    main()