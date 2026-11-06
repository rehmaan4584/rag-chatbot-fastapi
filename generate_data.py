import os
import random
import sys

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "students")

FIRST_NAMES = [
    "Ahmed", "Ali", "Bilal", "Hamza", "Usman", "Zain", "Hassan", "Saad",
    "Taha", "Umar", "Fahad", "Danish", "Arslan", "Kashif", "Noman", "Rizwan",
    "Shahid", "Waqas", "Yasir", "Zohaib", "Ayesha", "Fatima", "Hira", "Mahnoor",
    "Sana", "Zainab", "Iqra", "Maryam", "Amna", "Areeba", "Eman", "Laiba",
    "Noor", "Rabia", "Sadia", "Tehreem", "Urwa", "Warda", "Yusra", "Zoya",
    "Adeel", "Faizan", "Gulfam", "Haris", "Imran", "Junaid", "Kamran", "Luqman",
]
LAST_NAMES = [
    "Khan", "Ahmed", "Malik", "Raza", "Sheikh", "Butt", "Qureshi", "Siddiqui",
    "Abbasi", "Awan", "Bhatti", "Chaudhry", "Dar", "Farooq", "Gill", "Hashmi",
    "Iqbal", "Javed", "Kazmi", "Lodhi", "Mirza", "Nawaz", "Pirzada", "Rana",
    "Saeed", "Tariq", "Ullah", "Warsi", "Yousaf", "Zaidi", "Baig", "Chohan",
]
CITIES = [
    "Lahore", "Karachi", "Islamabad", "Multan", "Faisalabad", "Peshawar",
    "Quetta", "Rawalpindi", "Hyderabad", "Sialkot", "Gujranwala", "Bahawalpur",
    "Sargodha", "Sukkur",
]

PROGRAMS = {
    "BS Computer Science": ["Data Structures", "Operating Systems", "Databases", "Computer Networks", "Artificial Intelligence", "Web Engineering", "Compiler Construction", "Discrete Mathematics"],
    "BS Software Engineering": ["Software Design", "Software Testing", "Requirements Engineering", "Mobile Development", "DevOps", "Databases", "Software Project Management", "Object Oriented Programming"],
    "BS Data Science": ["Statistics", "Machine Learning", "Data Mining", "Deep Learning", "Databases", "Big Data", "Data Visualization", "Artificial Intelligence"],
    "BBA": ["Marketing", "Accounting", "Finance", "Human Resource Management", "Business Analytics", "Economics", "Operations Management", "Corporate Law"],
}
PROGRAM_CODES = {
    "BS Computer Science": "CS",
    "BS Software Engineering": "SE",
    "BS Data Science": "DS",
    "BBA": "BBA",
}


def grade_for(marks):
    if marks >= 90:
        return "A+", 4.0
    if marks >= 80:
        return "A", 3.7
    if marks >= 70:
        return "B", 3.3
    if marks >= 60:
        return "C", 2.7
    if marks >= 50:
        return "D", 2.0
    return "F", 0.0


def make_record(index, rng):
    name = f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"
    program = rng.choice(list(PROGRAMS.keys()))
    roll = f"2024-{PROGRAM_CODES[program]}-{index:04d}"
    semester = rng.randint(1, 8)
    courses = rng.sample(PROGRAMS[program], 4)

    lines = [
        "Student Record",
        f"Name: {name}",
        f"Roll No: {roll}",
        f"Program: {program}",
        f"Semester: {semester}",
        f"Section: {rng.choice(['A', 'B', 'C'])}",
        f"City: {rng.choice(CITIES)}",
        f"Email: {name.lower().replace(' ', '.')}@university.edu.pk",
        f"Enrollment Year: {rng.choice([2021, 2022, 2023, 2024])}",
        "Courses:",
    ]

    total_points = 0.0
    for course in courses:
        marks = rng.randint(40, 100)
        grade, points = grade_for(marks)
        total_points += points
        lines.append(f"  - {course}: {marks} marks ({grade})")

    cgpa = round(total_points / len(courses), 2)
    lines += [
        f"CGPA: {cgpa}",
        f"Attendance: {rng.randint(55, 100)}%",
        f"Fee Status: {rng.choice(['Paid', 'Paid', 'Partial', 'Unpaid'])}",
    ]
    return f"student_{index:04d}.txt", "\n".join(lines)


def main(count=1000):
    os.makedirs(DATA_DIR, exist_ok=True)
    rng = random.Random(42)
    for index in range(1, count + 1):
        filename, content = make_record(index, rng)
        with open(os.path.join(DATA_DIR, filename), "w", encoding="utf-8") as f:
            f.write(content)
    print(f"Generated {count} student records at: {DATA_DIR}")


if __name__ == "__main__":
    total = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    main(total)
