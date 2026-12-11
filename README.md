# Student Attendance Tracker *(Öğrenci Devam Takip Otomasyonu)*

[![CI](https://github.com/Bashar-Bkaya/ogrenci-devam-takip/actions/workflows/ci.yml/badge.svg)](https://github.com/Bashar-Bkaya/ogrenci-devam-takip/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![PyQt6](https://img.shields.io/badge/GUI-PyQt6-41CD52?logo=qt&logoColor=white)](https://www.riverbankcomputing.com/software/pyqt/)
[![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A desktop student attendance management application built with **Python**, **PyQt6**, and **SQLite** (Turkish UI). Designed with a clean layered architecture separating persistence, validation, styling, and views, with support for standalone packaging via PyInstaller.

![Dashboard](docs/screenshots/dashboard.png)

## Features

- **Dashboard:** Live summary metrics (total students, courses, distinct attendance sessions, overall attendance rate) and the 5 most recent entries.
- **Student Management (CRUD):** Create, search, update, and delete students with Turkish-aware name normalization and strict input validation.
- **Course Management (CRUD):** Configure course codes, names, planned session counts, and per-course allowed absence limits.
- **Smart Attendance Entry:** Prioritizes previously enrolled students in bold, flags entries already recorded for the selected date (`✓`), prevents future dates, and blocks duplicate `(student, course, date)` records at the database level.
- **Attendance Analytics & Risk Tracking:** Filter reports by student or course, inspect visual attendance progress bars, and automatically flag students exceeding a course's absence limit.

## Screenshots

### Attendance Entry
![Attendance Page](docs/screenshots/attendance.png)

### Attendance Reports
![Reports Page](docs/screenshots/reports.png)

<details>
<summary>More screenshots (Students & Courses Management)</summary>

#### Students Management
![Students Page](docs/screenshots/students.png)

#### Courses Management
![Courses Page](docs/screenshots/courses.png)

</details>

## Architecture & Project Structure

The codebase follows a lightweight **Repository Pattern** with parameterized SQLite queries, transactional context-managed connections, foreign-key cascading deletes, and automatic lightweight schema migrations on startup.

```text
ogrenci-devam-takip/
├── .github/workflows/
│   └── ci.yml                   # Automated headless test pipeline
├── app/
│   ├── database/
│   │   ├── connection.py        # Connection context manager, schema & migrations
│   │   ├── student_repo.py      # Student CRUD & search queries
│   │   ├── course_repo.py       # Course CRUD & limit validation
│   │   └── attendance_repo.py   # Attendance records, stats & aggregations
│   ├── views/
│   │   ├── main_window.py       # Sidebar navigation & stacked views
│   │   ├── dashboard_page.py    # KPI cards & recent records
│   │   ├── students_page.py     # Student management UI
│   │   ├── courses_page.py      # Course management UI
│   │   ├── attendance_page.py   # Attendance entry & history UI
│   │   └── reports_page.py      # Filtered attendance reports UI
│   ├── styles/
│   │   └── style.qss            # Custom Qt stylesheet
│   ├── tests/
│   │   ├── test_validators.py
│   │   ├── test_repositories.py
│   │   └── test_attendance_limit.py
│   ├── validators.py            # Input validation & Turkish text normalization
│   └── main.py                  # Application entry point
├── docs/screenshots/            # Application UI screenshots
├── seed_data.py                 # Deterministic sample dataset generator
├── requirements.txt
└── LICENSE
```

## Database Schema (SQLite)

```mermaid
erDiagram
    STUDENTS ||--o{ ATTENDANCE : has
    COURSES ||--o{ ATTENDANCE : tracks

    STUDENTS {
        INTEGER id PK
        TEXT student_no UK
        TEXT first_name
        TEXT last_name
        TIMESTAMP created_at
    }

    COURSES {
        INTEGER id PK
        TEXT course_code UK
        TEXT course_name
        INTEGER total_sessions "DEFAULT 14, > 0"
        INTEGER allowed_absences "DEFAULT 3, >= 0"
        TIMESTAMP created_at
    }

    ATTENDANCE {
        INTEGER id PK
        INTEGER student_id FK "ON DELETE CASCADE"
        INTEGER course_id FK "ON DELETE CASCADE"
        TEXT attendance_date "UNIQUE(student_id, course_id, attendance_date)"
        TEXT status "CHECK(Present | Absent)"
    }
```

## Getting Started

### Prerequisites

- Python 3.11+

### Installation

1. Clone the repository and create a virtual environment:

   ```bash
   git clone https://github.com/Bashar-Bkaya/ogrenci-devam-takip.git
   cd ogrenci-devam-takip
   python -m venv .venv
   ```

2. Activate the virtual environment:

   - **Windows (PowerShell):**
     ```powershell
     .venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux:**
     ```bash
     source .venv/bin/activate
     ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. *(Optional)* Populate the database with sample data:

   ```bash
   python seed_data.py
   ```

5. Run the application:

   ```bash
   python app/main.py
   ```

## Running Tests

Tests run headlessly with isolated temporary SQLite databases:

```bash
python -m unittest discover -s app/tests -t app -v
```

On headless Linux environments, set `QT_QPA_PLATFORM=offscreen`:

```bash
QT_QPA_PLATFORM=offscreen python -m unittest discover -s app/tests -t app -v
```

## Building a Standalone Executable (Optional)

To package the app into a single Windows executable using [PyInstaller](https://pyinstaller.org/):

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name OgrenciDevamTakip --paths app --add-data "app/styles;styles" app/main.py
```

The output executable will be created in `dist/OgrenciDevamTakip.exe`, and it will store its SQLite database in a `data/` folder alongside the executable.

## License

This project is licensed under the [MIT License](LICENSE).
