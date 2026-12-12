"""Request handling for projects: the main CRUD workflow (interface layer)."""

from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for

import business_logic as logic

projects_bp = Blueprint("projects", __name__)


def _render_form(project, form, errors, status=200):
    return render_template(
        "add_project.html",
        project=project,
        form=form,
        errors=errors,
        current_year=date.today().year,
    ), status


# -------- READ: list all projects --------
@projects_bp.route("/projects")
def projects():
    overview = logic.get_overview()
    return render_template(
        "projects.html",
        projects=overview["projects"],
        profile=overview["profile"],
        publication=overview["publication"],
    )


# -------- CREATE: add a new project --------
@projects_bp.route("/projects/add", methods=["GET", "POST"])
def add_new_project():
    if logic.get_profile() is None:
        flash("Please create your profile before adding projects.", "error")
        return redirect(url_for("profile.profile"))

    if request.method == "POST":
        try:
            logic.add_project(request.form)
        except logic.ValidationError as error:
            flash(str(error), "error")
            return _render_form(None, request.form, error.errors, 400)
        except logic.RuleViolation as error:
            flash(str(error), "error")
            return redirect(url_for("profile.profile"))

        flash("Project added successfully.", "success")
        return redirect(url_for("projects.projects"))

    return _render_form(None, {}, {})


# -------- UPDATE: edit a project --------
@projects_bp.route("/projects/edit/<int:project_id>", methods=["GET", "POST"])
def edit_project(project_id):
    try:
        project = logic.get_project(project_id)
    except logic.NotFound as error:
        flash(str(error), "error")
        return redirect(url_for("projects.projects"))

    if request.method == "POST":
        try:
            logic.update_project(project_id, request.form)
        except logic.ValidationError as error:
            flash(str(error), "error")
            return _render_form(project, request.form, error.errors, 400)
        except logic.NotFound as error:
            flash(str(error), "error")
            return redirect(url_for("projects.projects"))

        flash("Project updated successfully.", "success")
        return redirect(url_for("projects.projects"))

    return _render_form(project, project, {})


# -------- DELETE: remove a project (POST only, never GET) --------
@projects_bp.route("/projects/delete/<int:project_id>", methods=["POST"])
def delete_project(project_id):
    try:
        logic.delete_project(project_id)
    except (logic.NotFound, logic.RuleViolation) as error:
        flash(str(error), "error")
    else:
        flash("Project deleted successfully.", "success")
    return redirect(url_for("projects.projects"))
