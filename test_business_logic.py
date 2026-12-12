"""Checks for the business rules, transactions and web routes.

Run:  python test_business_logic.py
Every test uses its own temporary database, so your real data is never touched.
"""

import os
import tempfile

import business_logic as logic
import database
from app import create_app

PROFILE = {
    "full_name": "Sara Al-Harbi",
    "major": "Computer Science",
    "email": "sara@example.com",
    "about": "I build web applications.",
}

PROJECT = {
    "name": "Study Planner",
    "description": "Plans weekly study sessions.",
    "year": "2025",
    "technologies": "Python, PySide6",
    "link": "",
}


def fresh_database():
    """Point the app at a new, empty database file and return its path."""
    path = os.path.join(tempfile.mkdtemp(), "test.db")
    database.configure(path)
    database.init_db()
    return path


def expect(exception_type, function, *args):
    """Run function and return the exception it raised (it must raise one)."""
    try:
        function(*args)
    except exception_type as error:
        return error
    raise AssertionError(f"{function.__name__} should raise {exception_type.__name__}")


# ---------------------------------------------------------------- CRUD

def test_project_crud_workflow():
    fresh_database()
    logic.save_profile(PROFILE)

    project_id = logic.add_project(PROJECT)                      # create
    assert logic.get_project(project_id)["name"] == "Study Planner"  # read

    logic.update_project(project_id, {**PROJECT, "name": "Planner v2"})  # update
    assert logic.get_project(project_id)["name"] == "Planner v2"

    logic.delete_project(project_id)                             # delete
    assert logic.list_projects() == []


def test_missing_project_is_reported():
    fresh_database()
    logic.save_profile(PROFILE)
    expect(logic.NotFound, logic.get_project, 999)
    expect(logic.NotFound, logic.update_project, 999, PROJECT)
    expect(logic.NotFound, logic.delete_project, 999)


def test_invalid_input_is_not_saved():
    fresh_database()
    logic.save_profile(PROFILE)
    error = expect(logic.ValidationError, logic.add_project, {**PROJECT, "year": "1990"})
    assert "year" in error.errors
    assert logic.list_projects() == []


def test_data_persists_after_restart():
    path = fresh_database()
    logic.save_profile(PROFILE)
    logic.add_project(PROJECT)

    create_app({"DATABASE": path, "TESTING": True})  # start the app again
    assert logic.get_profile()["full_name"] == "Sara Al-Harbi"
    assert len(logic.list_projects()) == 1


# ---------------------------------------------------------------- rules

def test_rule_project_needs_a_profile():
    fresh_database()
    error = expect(logic.RuleViolation, logic.add_project, PROJECT)
    assert "profile" in str(error)


def test_publish_rejected_when_not_ready():
    fresh_database()
    error = expect(logic.RuleViolation, logic.publish_portfolio)
    assert error.messages == ["Complete your personal profile.", "Add at least one project."]

    logic.save_profile(PROFILE)
    error = expect(logic.RuleViolation, logic.publish_portfolio)
    assert error.messages == ["Add at least one project."]
    assert logic.get_overview()["publication"] is None


def test_publish_accepted_when_ready():
    fresh_database()
    logic.save_profile(PROFILE)
    logic.add_project(PROJECT)

    slug = logic.publish_portfolio()
    assert len(slug) >= 10
    assert logic.publish_portfolio() == slug  # publishing again keeps the same link

    portfolio = logic.get_public_portfolio(slug)
    assert portfolio["profile"]["full_name"] == "Sara Al-Harbi"
    assert len(portfolio["projects"]) == 1


def test_published_portfolio_keeps_its_last_project():
    fresh_database()
    logic.save_profile(PROFILE)
    project_id = logic.add_project(PROJECT)
    logic.publish_portfolio()

    expect(logic.RuleViolation, logic.delete_project, project_id)  # rejected
    assert len(logic.list_projects()) == 1

    logic.unpublish_portfolio()
    logic.delete_project(project_id)  # accepted after unpublishing
    assert logic.list_projects() == []


def test_unpublish_stops_the_public_link():
    fresh_database()
    logic.save_profile(PROFILE)
    logic.add_project(PROJECT)
    slug = logic.publish_portfolio()

    logic.unpublish_portfolio()
    expect(logic.NotFound, logic.get_public_portfolio, slug)
    expect(logic.RuleViolation, logic.unpublish_portfolio)


# ---------------------------------------------------------------- who can open the link

def published_portfolio():
    """A fresh database with a complete, published portfolio. Returns its slug."""
    fresh_database()
    logic.save_profile(PROFILE)
    logic.add_project(PROJECT)
    return logic.publish_portfolio()


def test_new_publication_is_public():
    slug = published_portfolio()
    assert logic.get_overview()["publication"]["visibility"] == "public"
    assert logic.get_public_portfolio(slug)["profile"]["full_name"] == "Sara Al-Harbi"


def test_visibility_needs_a_published_portfolio():
    fresh_database()
    expect(logic.RuleViolation, logic.set_visibility, "code")


def test_unknown_visibility_is_rejected():
    published_portfolio()
    expect(logic.RuleViolation, logic.set_visibility, "everyone")
    assert logic.get_overview()["publication"]["visibility"] == "public"


def test_private_link_needs_the_right_code():
    slug = published_portfolio()
    code = logic.set_visibility("code")["access_code"]
    assert len(code) == 6

    error = expect(logic.AccessCodeRequired, logic.get_public_portfolio, slug)
    assert error.wrong is False                       # no code yet: ask for it
    error = expect(logic.AccessCodeRequired, logic.get_public_portfolio, slug, "WRONG1")
    assert error.wrong is True                        # rejected
    typed = " " + code[:3].lower() + "-" + code[3:].lower() + " "
    assert logic.get_public_portfolio(slug, typed)["projects"]  # accepted


def test_new_code_replaces_the_old_one():
    slug = published_portfolio()
    old_code = logic.set_visibility("code")["access_code"]
    new_code = logic.regenerate_access_code()
    assert new_code != old_code
    expect(logic.AccessCodeRequired, logic.get_public_portfolio, slug, old_code)
    assert logic.get_public_portfolio(slug, new_code)


def test_new_code_only_for_private_portfolios():
    published_portfolio()
    expect(logic.RuleViolation, logic.regenerate_access_code)


def test_hidden_link_shows_nothing():
    slug = published_portfolio()
    logic.set_visibility("hidden")
    expect(logic.PortfolioHidden, logic.get_public_portfolio, slug)

    logic.set_visibility("public")  # the same link works again
    assert logic.get_public_portfolio(slug)


# ---------------------------------------------------------------- transactions

def test_failed_transaction_is_rolled_back():
    fresh_database()
    try:
        with database.transaction() as conn:
            database.save_profile(conn, PROFILE)
            raise RuntimeError("simulated failure after the first write")
    except RuntimeError:
        pass
    assert logic.get_profile() is None  # the write was rolled back


def test_database_failure_raises_safe_error():
    database.configure(tempfile.mkdtemp())  # a folder, not a database file
    error = expect(database.DatabaseError, logic.get_profile)
    assert "could not" in str(error)


# ---------------------------------------------------------------- web routes

def make_client():
    path = os.path.join(tempfile.mkdtemp(), "test.db")
    app = create_app({"DATABASE": path, "TESTING": True})
    return app, app.test_client()


def test_pages_load():
    _, client = make_client()
    for url in ["/", "/profile", "/projects", "/publish"]:
        assert client.get(url).status_code == 200, url
    assert client.get("/portfolio/not-a-real-link").status_code == 404


def test_invalid_form_shows_errors_and_keeps_input():
    _, client = make_client()
    response = client.post("/profile", data={**PROFILE, "email": "not-an-email"})
    page = response.get_data(as_text=True)
    assert response.status_code == 400
    assert "Please enter a valid email address" in page
    assert 'value="Sara Al-Harbi"' in page


def test_valid_form_redirects_after_post():
    _, client = make_client()
    response = client.post("/profile", data=PROFILE)
    assert response.status_code == 302  # Post/Redirect/Get


def test_changes_require_post():
    _, client = make_client()
    assert client.get("/projects/delete/1").status_code == 405
    assert client.get("/unpublish").status_code == 405
    assert client.get("/publish/visibility").status_code == 405


def test_user_content_is_escaped():
    _, client = make_client()
    client.post("/profile", data={**PROFILE, "about": "<script>alert(1)</script>"})
    page = client.get("/profile").get_data(as_text=True)
    assert "<script>alert(1)</script>" not in page
    assert "&lt;script&gt;" in page


def test_private_link_routes():
    _, client = make_client()
    client.post("/profile", data=PROFILE)
    client.post("/projects/add", data=PROJECT)
    client.post("/publish")
    client.post("/publish/visibility", data={"visibility": "code"})
    publication = logic.get_overview()["publication"]
    url = "/portfolio/" + publication["public_slug"]

    page = client.get(url)
    assert page.status_code == 200 and "Access code" in page.get_data(as_text=True)
    assert "Sara Al-Harbi" not in page.get_data(as_text=True)  # nothing leaks

    wrong = client.post(url, data={"access_code": "WRONG1"})
    assert wrong.status_code == 403 and "not correct" in wrong.get_data(as_text=True)

    right = client.post(url, data={"access_code": publication["access_code"]})
    assert right.status_code == 200 and "Sara Al-Harbi" in right.get_data(as_text=True)

    client.post("/publish/visibility", data={"visibility": "hidden"})
    hidden = client.get(url)
    assert hidden.status_code == 403 and "Sara Al-Harbi" not in hidden.get_data(as_text=True)


def test_database_failure_shows_friendly_page():
    app, client = make_client()
    database.configure(tempfile.mkdtemp())  # break the database on purpose
    response = client.get("/")
    page = response.get_data(as_text=True)
    assert response.status_code == 500
    assert "Database problem" in page
    assert "Traceback" not in page and "sqlite3" not in page


if __name__ == "__main__":
    import logging

    logging.disable(logging.CRITICAL)  # hide the expected error log of the last test
    tests = [(name, test) for name, test in globals().items() if name.startswith("test_")]
    for name, test in tests:
        test()
        print(f"PASS  {name}")
    print(f"\nAll {len(tests)} business-logic and route tests passed.")
