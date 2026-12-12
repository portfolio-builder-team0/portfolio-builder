"""Portfolio Builder: application entry point.

Run with either command from this folder:
    python app.py
    flask --app app run
"""

import logging

from flask import Flask, render_template

import database
from config import Config
from portfolio_routes import portfolio_bp
from profile_routes import profile_bp
from projects_routes import projects_bp


def create_app(overrides=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if overrides:
        app.config.update(overrides)

    database.configure(app.config["DATABASE"])
    database.init_db()

    app.register_blueprint(portfolio_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(projects_bp)

    register_error_handlers(app)
    return app


def register_error_handlers(app):
    """Show friendly pages instead of technical error details."""

    @app.errorhandler(404)
    def not_found(error):
        return render_template(
            "error.html",
            code=404,
            title="Page not found",
            message="The page or portfolio you are looking for does not exist.",
        ), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return render_template(
            "error.html",
            code=405,
            title="Action not allowed",
            message="Changes can only be made using the buttons and forms of the site.",
        ), 405

    @app.errorhandler(database.DatabaseError)
    def database_error(error):
        # The full technical error goes to the server log, not to the user.
        app.logger.exception("Database error")
        return render_template(
            "error.html",
            code=500,
            title="Database problem",
            message=str(error) + " Please try again.",
        ), 500

    @app.errorhandler(500)
    def server_error(error):
        return render_template(
            "error.html",
            code=500,
            title="Something went wrong",
            message="An unexpected error happened. No changes were saved.",
        ), 500


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    application = create_app()
    application.run(host="127.0.0.1", port=5000, debug=application.config["DEBUG"])
