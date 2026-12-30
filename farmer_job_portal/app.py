"""Farmer Job Portal - main application file. Run with: python app.py"""
import os
import secrets

from dotenv import load_dotenv
from flask import Flask, abort, render_template, request, session

load_dotenv()

from db import close_db, query  # noqa: E402  (needs .env loaded first)
from routes.admin import admin_bp  # noqa: E402
from routes.auth import auth_bp  # noqa: E402
from routes.farmer import farmer_bp  # noqa: E402
from routes.worker import worker_bp  # noqa: E402


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY") or secrets.token_hex(32)
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    app.config["SESSION_COOKIE_SECURE"] = os.getenv("SESSION_COOKIE_SECURE", "0") == "1"

    app.teardown_appcontext(close_db)
    for blueprint in (auth_bp, farmer_bp, worker_bp, admin_bp):
        app.register_blueprint(blueprint)

    def csrf_token():
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_hex(16)
        return session["csrf_token"]

    app.jinja_env.globals["csrf_token"] = csrf_token

    @app.before_request
    def check_csrf():
        """Reject any form submission that does not carry our secret token."""
        if request.method == "POST":
            sent = request.form.get("csrf_token", "")
            expected = session.get("csrf_token", "")
            if not expected or not secrets.compare_digest(sent.encode(), expected.encode()):
                abort(400, "Your form has expired. Go back, refresh the page and try again.")

    @app.route("/")
    def home():
        stats = query(
            "SELECT (SELECT COUNT(*) FROM farmers) AS farmers,"
            " (SELECT COUNT(*) FROM workers) AS workers,"
            " (SELECT COUNT(*) FROM jobs WHERE status='open' AND job_date >= CURDATE()) AS jobs",
            one=True,
        )
        return render_template("home.html", stats=stats)

    @app.errorhandler(400)
    @app.errorhandler(403)
    @app.errorhandler(404)
    @app.errorhandler(500)
    def show_error(error):
        code = getattr(error, "code", 500)
        message = getattr(error, "description", "Something went wrong.")
        if code == 500:
            message = "Server error. Check that MySQL is running and see the terminal for details."
        return render_template("error.html", code=code, message=message), code

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG") == "1")
