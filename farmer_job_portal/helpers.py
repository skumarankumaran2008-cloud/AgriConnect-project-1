"""Login protection, form validation and the accept/reject logic."""
import re
from datetime import date
from decimal import Decimal, InvalidOperation
from functools import wraps

from flask import flash, redirect, session, url_for

from db import get_db, query

TABLES = {"farmer": "farmers", "worker": "workers", "admin": "admins"}


def login_required(role):
    """Only allow a logged-in user of the given role to open the page."""
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            user = None
            if session.get("role") == role and session.get("user_id") is not None:
                user = query(f"SELECT id, is_active FROM {TABLES[role]} WHERE id=%s", (session.get("user_id"),), one=True)
            # A deleted or blocked account is logged out immediately
            if not user or not user.get("is_active", 1):
                session.clear()
                flash(f"Please log in as {role} to continue.", "error")
                return redirect(url_for("auth.login", role=role))
            return view(*args, **kwargs)
        return wrapped
    return decorator


def validate_registration(form):
    errors = []
    if not 3 <= len(form["name"]) <= 100:
        errors.append("Name must be 3 to 100 characters.")
    if not re.fullmatch(r"[6-9][0-9]{9}", form["phone"]):
        errors.append("Enter a valid 10-digit mobile number starting with 6-9.")
    if not 2 <= len(form["location"]) <= 100:
        errors.append("Location must be 2 to 100 characters.")
    password = form["password"]
    if len(password) < 8 or not re.search(r"[A-Za-z]", password) or not re.search(r"[0-9]", password):
        errors.append("Password needs at least 8 characters with letters and numbers.")
    if password != form["confirm_password"]:
        errors.append("Passwords do not match.")
    return errors


def validate_job(form):
    errors = []
    if not 3 <= len(form["title"]) <= 100:
        errors.append("Job title must be 3 to 100 characters.")
    if not 2 <= len(form["location"]) <= 100:
        errors.append("Location must be 2 to 100 characters.")
    try:
        salary = Decimal(form["salary"])
        if not salary.is_finite() or not 1 <= salary <= 1000000:
            errors.append("Salary must be between 1 and 10,00,000.")
        elif salary.as_tuple().exponent < -2:
            errors.append("Salary can have at most 2 decimal places.")
    except InvalidOperation:
        errors.append("Salary must be a valid number.")
    try:
        if date.fromisoformat(form["job_date"]) < date.today():
            errors.append("Job date cannot be in the past.")
    except ValueError:
        errors.append("Choose a valid job date.")
    if not re.fullmatch(r"[0-9]{1,3}", form["workers_needed"]) or not 1 <= int(form["workers_needed"]) <= 500:
        errors.append("Number of workers must be between 1 and 500.")
    if len(form["description"]) > 500:
        errors.append("Description can be at most 500 characters.")
    return errors


def set_application_status(app_id, status, farmer_id=None):
    """Accept or reject an application. Returns (success, message).

    farmer_id limits a farmer to their own jobs; admin passes None.
    """
    if status not in ("accepted", "rejected"):
        return False, "Invalid action."
    db = get_db()
    db.begin()
    try:
        with db.cursor() as cur:
            # FOR UPDATE locks both the application and job rows so concurrent accepts cannot exceed workers_needed
            sql = ("SELECT a.job_id, a.status, j.workers_needed, j.farmer_id FROM applications a"
                   " JOIN jobs j ON j.id = a.job_id WHERE a.id=%s FOR UPDATE")
            cur.execute(sql, (app_id,))
            row = cur.fetchone()
            if not row or (farmer_id is not None and row["farmer_id"] != farmer_id):
                return False, "Application not found."
            if status == "accepted" and row["status"] != "accepted":
                cur.execute("SELECT COUNT(*) AS total FROM applications"
                            " WHERE job_id=%s AND status='accepted' FOR UPDATE", (row["job_id"],))
                if cur.fetchone()["total"] >= row["workers_needed"]:
                    return False, "All worker places for this job are already filled."
            cur.execute("UPDATE applications SET status=%s WHERE id=%s", (status, app_id))
        db.commit()
        return True, f"Application {status}."
    finally:
        db.rollback()  # releases the row lock; does nothing after a commit
