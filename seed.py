"""Load synthetic (made-up) sample data for testing and the demonstration.

    python seed.py            load the sample data into an empty database
    python seed.py --reset    delete ALL existing data first, then load it
    python seed.py --empty    delete ALL existing data and leave it empty

The person and projects below are fictional.
"""

import sys

import business_logic as logic
import database
from config import Config

SAMPLE_PROFILE = {
    "full_name": "Mohammed Almailki",
    "major": "Computer Science",
    "email": "mohammed.almailki@example.com",
    "about": (
        "Final-year computer science student who enjoys building web and "
        "desktop applications with Python. Interested in databases, clean "
        "user interfaces and software that solves everyday problems."
    ),
}

SAMPLE_PROJECTS = [
    {
        "name": "Campus Equipment Requests",
        "description": "A Flask web app where students request lab equipment "
                       "and staff approve or reject each request.",
        "year": "2026",
        "technologies": "Python, Flask, SQLite, Jinja",
        "link": "https://example.com/equipment-requests",
    },
    {
        "name": "Study Planner",
        "description": "A PySide6 desktop planner that splits courses into "
                       "weekly study sessions and tracks progress.",
        "year": "2025",
        "technologies": "Python, PySide6, SQLite",
        "link": "",
    },
    {
        "name": "Library Loans Tracker",
        "description": "Tracks book loans and returns, and blocks a loan when "
                       "no copies are available.",
        "year": "2024",
        "technologies": "Python, SQLAlchemy",
        "link": "https://example.com/library-loans",
    },
]


def main():
    database.configure(Config.DATABASE)

    if "--empty" in sys.argv:
        database.reset_db()
        print("All data was deleted. The database is now empty.")
        return

    if "--reset" in sys.argv:
        database.reset_db()
        print("All tables were deleted and created again.")
    else:
        database.init_db()
        if logic.get_profile() is not None or logic.list_projects():
            print("The database already has data, so nothing was changed.")
            print("Run 'python seed.py --reset' to replace it with the sample data.")
            return

    logic.save_profile(SAMPLE_PROFILE)
    for project in SAMPLE_PROJECTS:
        logic.add_project(project)

    print(f"Sample profile and {len(SAMPLE_PROJECTS)} projects were added "
          f"to {Config.DATABASE}")


if __name__ == "__main__":
    main()
