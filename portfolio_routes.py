"""Request handling for the home page and publishing (interface layer)."""

from flask import Blueprint, abort, flash, redirect, render_template, url_for

import business_logic as logic

portfolio_bp = Blueprint("portfolio", __name__)


@portfolio_bp.route("/")
def home():
    return render_template("home.html", **logic.get_overview())


@portfolio_bp.route("/publish")
def publish():
    return render_template("publish.html", **logic.get_overview())


@portfolio_bp.route("/publish", methods=["POST"])
def publish_post():
    try:
        logic.publish_portfolio()
    except logic.RuleViolation as error:
        # Rejected case: tell the user exactly what is missing.
        flash("Publishing was rejected. " + " ".join(error.messages), "error")
        return redirect(url_for("portfolio.publish"))

    flash("Your portfolio is published. Share the link below.", "success")
    return redirect(url_for("portfolio.publish"))


@portfolio_bp.route("/unpublish", methods=["POST"])
def unpublish():
    try:
        logic.unpublish_portfolio()
    except logic.RuleViolation as error:
        flash(str(error), "error")
    else:
        flash("Your portfolio is no longer public. The old link stopped working.",
              "success")
    return redirect(url_for("portfolio.publish"))


@portfolio_bp.route("/portfolio/<public_slug>")
def public_portfolio(public_slug):
    try:
        portfolio = logic.get_public_portfolio(public_slug)
    except logic.NotFound:
        abort(404)
    return render_template("public_portfolio.html", **portfolio)
