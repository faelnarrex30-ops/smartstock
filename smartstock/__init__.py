"""SmartStock: Go-Mart Inventory Management System.

Run:  flask --app smartstock seed-db   (first time only)
      flask --app smartstock run
"""
import os

from flask import Flask, redirect, url_for

__version__ = "1.1.0"


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)

    # Default settings. Real values go in instance/config.py (see
    # config.example.py). Do not commit instance/config.py to Git.
    app.config.from_mapping(
        SECRET_KEY="dev-only-change-me",
        DATABASE=os.path.join(app.instance_path, "smartstock.sqlite"),
        DEFAULT_REORDER_LEVEL=5,
        APP_VERSION=__version__,
    )
    if test_config is None:
        app.config.from_pyfile("config.py", silent=True)
    else:
        app.config.update(test_config)

    os.makedirs(app.instance_path, exist_ok=True)

    from . import db
    db.init_app(app)

    from . import auth
    app.register_blueprint(auth.bp)
    auth.init_app(app)

    from .views import categories, dashboard, history, products, reports, stock, users
    for module in (dashboard, products, stock, history, reports, users, categories):
        app.register_blueprint(module.bp)

    @app.route("/")
    def index():
        return redirect(url_for("dashboard.home"))

    return app
