"""Application configuration for Portfolio Builder.

No real secrets are stored in this file. Values can be supplied through
environment variables; safe defaults are used for a local demonstration.

    PORTFOLIO_SECRET_KEY   Secret key used to sign the session cookie that
                           carries flash messages. If it is not set, a random
                           key is generated each time the app starts.
    PORTFOLIO_DATABASE     Path of the SQLite database file.
                           Default: portfolio.db next to this file.
    FLASK_DEBUG            Set to 1 to enable the debugger while developing.
                           Never enable it on a shared or public server.
"""

import os
import secrets
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


class Config:
    SECRET_KEY = os.environ.get("PORTFOLIO_SECRET_KEY") or secrets.token_hex(32)
    DATABASE = os.environ.get("PORTFOLIO_DATABASE") or str(BASE_DIR / "portfolio.db")
    DEBUG = os.environ.get("FLASK_DEBUG") == "1"
    TESTING = False
