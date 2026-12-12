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

Who can open the link (only for a published portfolio)
    Rule 5  The owner chooses: public (anyone with the link), code (only
            visitors who enter the access code) or hidden (the link is kept,
            but nobody can open it). Any other value is rejected.
    Rule 6  A wrong access code is rejected and shows nothing of the
            portfolio. A new code stops the old one from working.
"""

import secrets
import string

import database
from validation import validate_profile, validate_project

VISIBILITY_OPTIONS = {
    "public": "Public",
    "code": "Private with access code",
    "hidden": "Hidden",
}

# Letters and digits that are easy to read aloud (no 0/O or 1/I).
ACCESS_CODE_ALPHABET = "".join(
    ch for ch in string.ascii_uppercase + string.digits if ch not in "0O1I"
)
ACCESS_CODE_LENGTH = 6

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


class AccessCodeRequired(Exception):
    """The portfolio is private. wrong=True means a code was given but it is wrong."""

    def __init__(self, wrong=False):
        super().__init__("Wrong access code." if wrong else "Access code required.")
        self.wrong = wrong


class PortfolioHidden(Exception):
    """The owner has hidden the portfolio; nobody can open the link."""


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


def get_public_portfolio(public_slug, access_code=None):
    """What a visitor sees. Rules 5 and 6 decide whether they may see it."""
    with database.transaction() as conn:
        publication = database.get_publication_by_slug(conn, public_slug)
        if publication is None:
            raise NotFound("This portfolio does not exist or is no longer published.")

        if publication["visibility"] == "hidden":
            raise PortfolioHidden("The owner has made this portfolio private.")

        if publication["visibility"] == "code":
            if access_code is None:
                raise AccessCodeRequired()
            if not codes_match(access_code, publication["access_code"]):
                raise AccessCodeRequired(wrong=True)

        profile = database.get_profile(conn)
        projects = database.list_projects(conn)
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


def set_visibility(visibility):
    """Rule 5. Returns the publication after the change."""
    if visibility not in VISIBILITY_OPTIONS:
        raise RuleViolation("Please choose who can open your portfolio.")

    with database.transaction() as conn:
        publication = database.get_publication(conn)
        if publication is None:
            raise RuleViolation("Publish your portfolio first, then choose who can open it.")

        access_code = None
        if visibility == "code":
            # Keep the current code if there is one, so people who have it keep access.
            access_code = publication["access_code"] or new_access_code()

        database.update_visibility(conn, visibility, access_code)
        return database.get_publication(conn)


def regenerate_access_code():
    """Rule 6: a new code replaces the old one immediately."""
    with database.transaction() as conn:
        publication = database.get_publication(conn)
        if publication is None or publication["visibility"] != "code":
            raise RuleViolation("An access code is only used when the portfolio is private.")
        code = new_access_code()
        database.update_visibility(conn, "code", code)
        return code


def new_access_code():
    return "".join(
        secrets.choice(ACCESS_CODE_ALPHABET) for _ in range(ACCESS_CODE_LENGTH)
    )


def normalize_code(code):
    """' k7m-4qp ' -> 'K7M4QP' so small typing differences do not matter."""
    return "".join(ch for ch in (code or "").upper() if ch.isalnum())


def codes_match(entered, stored):
    if not stored:
        return False
    # compare_digest takes the same time for every wrong code (no timing hints).
    return secrets.compare_digest(
        normalize_code(entered).encode("utf-8"), stored.encode("utf-8")
    )


def unpublish_portfolio():
    with database.transaction() as conn:
        if database.delete_publication(conn) == 0:
            raise RuleViolation("Your portfolio is not published.")
