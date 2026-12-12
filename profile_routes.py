"""Request handling for the profile page (interface layer)."""

from flask import Blueprint, flash, redirect, render_template, request, url_for

import business_logic as logic

profile_bp = Blueprint("profile", __name__)


@profile_bp.route("/profile", methods=["GET", "POST"])
def profile():
    if request.method == "POST":
        try:
            logic.save_profile(request.form)
        except logic.ValidationError as error:
            # Show the form again with the user's input and the field errors.
            flash(str(error), "error")
            return render_template(
                "profile.html",
                profile=logic.get_profile(),
                form=request.form,
                errors=error.errors,
            ), 400

        flash("Your profile has been saved.", "success")
        # Post/Redirect/Get: refreshing the page will not resubmit the form.
        return redirect(url_for("profile.profile"))

    current_profile = logic.get_profile()
    return render_template(
        "profile.html",
        profile=current_profile,
        form=current_profile or {},
        errors={},
    )
