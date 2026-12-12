"""Input validation (server side).

Each function receives raw form values and returns two things:
    data    the cleaned values, ready to save (text stripped, year as int)
    errors  a dict {field_name: message}; empty when everything is valid

The templates show each message under its own field.
"""

import re
from datetime import date
from urllib.parse import urlparse

EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
MIN_PROJECT_YEAR = 2000


def _text(form, field):
    return (form.get(field) or "").strip()


def _check_text(errors, field, value, label, max_length, required=True):
    if not value:
        if required:
            errors[field] = f"{label} is required."
    elif len(value) > max_length:
        errors[field] = f"{label} must not exceed {max_length} characters."


def validate_profile(form):
    data = {
        "full_name": _text(form, "full_name"),
        "major": _text(form, "major"),
        "email": _text(form, "email"),
        "about": _text(form, "about"),
    }
    errors = {}

    _check_text(errors, "full_name", data["full_name"], "Full name", 100)
    _check_text(errors, "major", data["major"], "Major", 100)
    _check_text(errors, "about", data["about"], "About Me", 500)

    email = data["email"]
    if not email:
        errors["email"] = "Email is required."
    elif len(email) > 254 or not EMAIL_PATTERN.fullmatch(email):
        errors["email"] = "Please enter a valid email address, e.g. name@example.com."

    return data, errors


def validate_project(form):
    data = {
        "name": _text(form, "name"),
        "description": _text(form, "description"),
        "year": _text(form, "year"),
        "technologies": _clean_technologies(_text(form, "technologies")),
        "link": _text(form, "link"),
    }
    errors = {}

    _check_text(errors, "name", data["name"], "Project name", 100)
    _check_text(errors, "description", data["description"], "Description", 400)
    _check_text(
        errors, "technologies", data["technologies"], "Technologies", 150,
        required=False,
    )

    # Type and range check: the year must be a whole number in a sensible range.
    current_year = date.today().year
    if not data["year"]:
        errors["year"] = "Year is required."
    elif not data["year"].isdecimal():
        errors["year"] = "Year must be a whole number, e.g. 2025."
    else:
        data["year"] = int(data["year"])
        if not MIN_PROJECT_YEAR <= data["year"] <= current_year:
            errors["year"] = (
                f"Year must be between {MIN_PROJECT_YEAR} and {current_year}."
            )

    link = data["link"]
    if link:
        parsed = urlparse(link)
        if len(link) > 2048:
            errors["link"] = "Project link is too long."
        elif parsed.scheme not in ("http", "https") or not parsed.netloc:
            errors["link"] = "Please enter a valid URL starting with http:// or https://."

    return data, errors


def _clean_technologies(text):
    """'python,  flask ,,SQLite' -> 'python, flask, SQLite'"""
    parts = [part.strip() for part in text.split(",")]
    return ", ".join(part for part in parts if part)
