"""Checks for validation.py.

Run:  python test_validation.py
Each test uses plain assert statements, so no test framework is needed.
"""

from datetime import date

from validation import validate_profile, validate_project

VALID_PROFILE = {
    "full_name": "Sara Al-Harbi",
    "major": "Computer Science",
    "email": "sara@example.com",
    "about": "I build web applications.",
}

VALID_PROJECT = {
    "name": "Study Planner",
    "description": "Plans weekly study sessions.",
    "year": "2025",
    "technologies": "Python, PySide6",
    "link": "https://example.com/planner",
}


def test_valid_profile_has_no_errors():
    data, errors = validate_profile(VALID_PROFILE)
    assert errors == {}
    assert data["full_name"] == "Sara Al-Harbi"


def test_profile_text_is_trimmed():
    data, errors = validate_profile({**VALID_PROFILE, "full_name": "  Sara  "})
    assert errors == {}
    assert data["full_name"] == "Sara"


def test_profile_required_fields():
    _, errors = validate_profile({})
    assert set(errors) == {"full_name", "major", "email", "about"}


def test_profile_rejects_invalid_email():
    for email in ["abc", "a@b", "a b@example.com", "@example.com"]:
        _, errors = validate_profile({**VALID_PROFILE, "email": email})
        assert "email" in errors, email


def test_profile_rejects_long_about():
    _, errors = validate_profile({**VALID_PROFILE, "about": "x" * 501})
    assert "about" in errors


def test_valid_project_has_no_errors():
    data, errors = validate_project(VALID_PROJECT)
    assert errors == {}
    assert data["year"] == 2025  # converted from text to int


def test_project_link_is_optional():
    _, errors = validate_project({**VALID_PROJECT, "link": ""})
    assert errors == {}


def test_project_rejects_unsafe_or_invalid_links():
    for link in ["invalid-link", "javascript:alert(1)", "ftp://example.com", "https://"]:
        _, errors = validate_project({**VALID_PROJECT, "link": link})
        assert "link" in errors, link


def test_project_year_type_check():
    for year in ["abc", "20.5", "-2020", "²"]:
        _, errors = validate_project({**VALID_PROJECT, "year": year})
        assert errors.get("year", "").startswith("Year must be a whole number"), year


def test_project_year_range_check():
    next_year = str(date.today().year + 1)
    for year in ["1999", next_year]:
        _, errors = validate_project({**VALID_PROJECT, "year": year})
        assert errors.get("year", "").startswith("Year must be between"), year

    _, errors = validate_project({**VALID_PROJECT, "year": str(date.today().year)})
    assert errors == {}


def test_project_required_fields():
    _, errors = validate_project({})
    assert set(errors) == {"name", "description", "year"}


def test_technologies_are_cleaned():
    data, _ = validate_project({**VALID_PROJECT, "technologies": " python,, flask ,SQLite,"})
    assert data["technologies"] == "python, flask, SQLite"


if __name__ == "__main__":
    tests = [(name, test) for name, test in globals().items() if name.startswith("test_")]
    for name, test in tests:
        test()
        print(f"PASS  {name}")
    print(f"\nAll {len(tests)} validation tests passed.")
