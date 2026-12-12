"""Request handling for the home page, publishing and the public link (interface layer)."""

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

import business_logic as logic

portfolio_bp = Blueprint("portfolio", __name__)


@portfolio_bp.route("/")
def home():
    return render_template("home.html", **logic.get_overview())


# ---------------------------------------------------------------- owner side

@portfolio_bp.route("/publish")
def publish():
    return render_template(
        "publish.html",
        visibility_options=logic.VISIBILITY_OPTIONS,
        **logic.get_overview(),
    )


@portfolio_bp.route("/publish", methods=["POST"])
def publish_post():
    try:
        logic.publish_portfolio()
    except logic.RuleViolation as error:
        # Rejected case: tell the user exactly what is missing.
        flash("Publishing was rejected. " + " ".join(error.messages), "error")
        return redirect(url_for("portfolio.publish"))

    flash("Your portfolio is published. Choose who can open the link below.", "success")
    return redirect(url_for("portfolio.publish"))


@portfolio_bp.route("/publish/visibility", methods=["POST"])
def change_visibility():
    try:
        publication = logic.set_visibility(request.form.get("visibility", ""))
    except logic.RuleViolation as error:
        flash(str(error), "error")
    else:
        messages = {
            "public": "Your portfolio is public. Anyone with the link can open it.",
            "code": "Your portfolio is private. Share the access code below "
                    "with the people you choose.",
            "hidden": "Your portfolio is hidden. The link is kept, but nobody can open it.",
        }
        flash(messages[publication["visibility"]], "success")
    return redirect(url_for("portfolio.publish"))


@portfolio_bp.route("/publish/new-code", methods=["POST"])
def new_access_code():
    try:
        logic.regenerate_access_code()
    except logic.RuleViolation as error:
        flash(str(error), "error")
    else:
        flash("A new access code was created. The old code no longer works.", "success")
    return redirect(url_for("portfolio.publish"))


@portfolio_bp.route("/unpublish", methods=["POST"])
def unpublish():
    try:
        logic.unpublish_portfolio()
    except logic.RuleViolation as error:
        flash(str(error), "error")
    else:
        flash("Your portfolio is unpublished. The old link stopped working.", "success")
    return redirect(url_for("portfolio.publish"))


# ---------------------------------------------------------------- visitor side

@portfolio_bp.route("/portfolio/<public_slug>", methods=["GET", "POST"])
def public_portfolio(public_slug):
    # The code is sent with POST so it never appears in the address bar or history.
    access_code = request.form.get("access_code") if request.method == "POST" else None

    try:
        portfolio = logic.get_public_portfolio(public_slug, access_code)
    except logic.NotFound:
        abort(404)
    except logic.PortfolioHidden:
        return render_template("portfolio_private.html", mode="hidden"), 403
    except logic.AccessCodeRequired as error:
        status = 403 if error.wrong else 200
        return render_template(
            "portfolio_private.html",
            mode="code",
            public_slug=public_slug,
            wrong_code=error.wrong,
        ), status

    return render_template("public_portfolio.html", **portfolio)
