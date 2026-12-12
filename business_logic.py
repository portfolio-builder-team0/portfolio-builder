"""Business rules of Portfolio Builder.

Routes call the functions in this module; they never use the database
directly. Each function that changes data runs inside ONE transaction, so its
checks and writes succeed or fail together.

Business operation beyond CRUD: publishing the portfolio
    Rule 1  A portfolio can be published only when the profile is complete
            and it has at least one project.
            -> accepted: a random public link is created and stored.
            -> rejected: RuleViolation lists what is missing.
    Rule 2  Publishing twice keeps the same public link.
    Rule 3  A published portfolio must keep at least one project, so its
            last project cannot be deleted until it is unpublished.
    Rule 4  Projects belong to a profile, so the profile must exist before
            a project can be added.
"""

import secrets

import database
from validation import validate_profile, validate_project

REQUIRED_PROFILE_FIELDS = {
    "full_name": "full name",
    "major": "major",
    "email": "email",
    "about": "About Me",
}


class ValidationError(Exception):
    """Form input is invalid. errors maps each field to its message."""

    def __init__(self, errors):
        super().__init__("Please correct the highlighted fields.")
        self.errors = errors


class RuleViolation(Exception):
    """A business rule rejected the operation. messages explains why."""

    def __init__(self, *messages):
        super().__init__(" ".join(messages))
        self.messages = list(messages)


class NotFound(Exception):
    """The requested record does not exist."""


# ---------------------------------------------------------------- reading

def get_profile():
    with database.transaction() as conn:
        return database.get_profile(conn)


def list_projects():
    with database.transaction() as conn:
        return database.list_projects(conn)


def get_project(project_id):
    with database.transaction() as conn:
        project = database.get_project(conn, project_id)
    if project is None:
        raise NotFound("Project not found. It may have been deleted.")
    return project


def get_overview():
    """Everything the home and publish pages need, read in one transaction."""
    with database.transaction() as conn:
        profile = database.get_profile(conn)
        projects = database.list_projects(conn)
        publication = database.get_publication(conn)
    problems = check_publish_readiness(profile, projects)
    return {
        "profile": profile,
        "projects": projects,
        "publication": publication,
        "problems": problems,
        "ready": not problems,
    }


def get_public_portfolio(public_slug):
    with database.transaction() as conn:
        profile_id = database.get_profile_id_by_slug(conn, public_slug)
        if profile_id is None:
            raise NotFound("This portfolio does not exist or is no longer public.")
        profile = database.get_profile(conn)
        projects = database.list_projects(conn)
        publication = database.get_publication(conn)
    return {"profile": profile, "projects": projects, "publication": publication}


# ---------------------------------------------------------------- profile

def save_profile(form):
    data, errors = validate_profile(form)
    if errors:
        raise ValidationError(errors)
    with database.transaction() as conn:
        database.save_profile(conn, data)
    return data


# ---------------------------------------------------------------- projects

def add_project(form):
    data, errors = validate_project(form)
    if errors:
        raise ValidationError(errors)
    with database.transaction() as conn:
        if database.get_profile(conn) is None:  # Rule 4
            raise RuleViolation("Please create your profile before adding projects.")
        return database.insert_project(conn, data)


def update_project(project_id, form):
    data, errors = validate_project(form)
    if errors:
        raise ValidationError(errors)
    with database.transaction() as conn:
        if database.update_project(conn, project_id, data) == 0:
            raise NotFound("Project not found. It may have been deleted.")


def delete_project(project_id):
    with database.transaction() as conn:
        if database.get_project(conn, project_id) is None:
            raise NotFound("Project not found. It may have been deleted.")

        is_published = database.get_publication(conn) is not None
        if is_published and database.count_projects(conn) == 1:  # Rule 3
            raise RuleViolation(
                "Your portfolio is published and must keep at least one project.",
                "Add another project first, or unpublish the portfolio.",
            )

        database.delete_project(conn, project_id)


# ---------------------------------------------------------------- publishing

def check_publish_readiness(profile, projects):
    """Return a list of problems; an empty list means ready to publish."""
    problems = []

    if not profile:
        problems.append("Complete your personal profile.")
    else:
        for field, label in REQUIRED_PROFILE_FIELDS.items():
            if not (profile.get(field) or "").strip():
                problems.append(f"Fill in the {label} field of your profile.")

    if not projects:
        problems.append("Add at least one project.")

    return problems


def publish_portfolio():
    """Rules 1 and 2. Returns the public slug of the portfolio."""
    with database.transaction() as conn:
        profile = database.get_profile(conn)
        projects = database.list_projects(conn)

        problems = check_publish_readiness(profile, projects)
        if problems:
            raise RuleViolation(*problems)

        publication = database.get_publication(conn)
        if publication:
            return publication["public_slug"]

        public_slug = secrets.token_urlsafe(8)
        database.insert_publication(conn, public_slug)
        return public_slug


def unpublish_portfolio():
    with database.transaction() as conn:
        if database.delete_publication(conn) == 0:
            raise RuleViolation("Your portfolio is not published.")
