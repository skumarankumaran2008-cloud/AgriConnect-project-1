"""Registration, login and logout for all three roles."""
import pymysql
from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from db import execute, query
from helpers import TABLES, validate_registration

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register/<role>", methods=["GET", "POST"])
def register(role):
    if role not in ("farmer", "worker"):
        abort(404)
    form = {}
    if request.method == "POST":
        fields = ("name", "phone", "location", "password", "confirm_password")
        form = {f: request.form.get(f, "") for f in fields}
        for f in ("name", "phone", "location"):
            form[f] = form[f].strip()
        errors = validate_registration(form)
        if not errors:
            try:
                execute(
                    f"INSERT INTO {TABLES[role]} (name, phone, location, password_hash) VALUES (%s,%s,%s,%s)",
                    (form["name"], form["phone"], form["location"], generate_password_hash(form["password"])),
                )
                flash("Registration successful. Please log in.", "success")
                return redirect(url_for("auth.login", role=role))
            except pymysql.err.IntegrityError:
                errors.append("This mobile number is already registered.")
        for error in errors:
            flash(error, "error")
    return render_template("register.html", role=role, form=form)


@auth_bp.route("/login/<role>", methods=["GET", "POST"])
def login(role):
    if role not in TABLES:
        abort(404)
    username = ""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        column = "username" if role == "admin" else "phone"
        user = query(f"SELECT * FROM {TABLES[role]} WHERE {column}=%s", (username,), one=True)
        if not user or not check_password_hash(user["password_hash"], password):
            flash("Wrong login details. Please try again.", "error")
        elif not user.get("is_active", 1):
            flash("Your account is blocked. Contact the admin.", "error")
        else:
            session.clear()
            session["user_id"] = user["id"]
            session["role"] = role
            session["name"] = user.get("name") or user.get("username")
            flash("Login successful.", "success")
            return redirect(url_for(f"{role}.dashboard"))
    return render_template("login.html", role=role, username=username)


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have logged out.", "success")
    return redirect(url_for("home"))
