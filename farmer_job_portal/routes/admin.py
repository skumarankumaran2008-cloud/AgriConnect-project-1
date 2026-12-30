"""Admin module: manage users, jobs and applications."""
from datetime import date

from flask import Blueprint, abort, flash, redirect, render_template, url_for

from db import execute, query
from helpers import login_required, set_application_status

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def done(ok, message):
    flash(message, "success" if ok else "error")
    return redirect(url_for("admin.dashboard"))


@admin_bp.route("/dashboard")
@login_required("admin")
def dashboard():
    return render_template(
        "admin/dashboard.html",
        farmers=query("SELECT * FROM farmers ORDER BY id DESC"),
        workers=query("SELECT * FROM workers ORDER BY id DESC"),
        jobs=query(
            "SELECT j.*, f.name AS farmer,"
            " (SELECT COUNT(*) FROM applications a WHERE a.job_id=j.id AND a.status='accepted') AS filled"
            " FROM jobs j JOIN farmers f ON f.id=j.farmer_id ORDER BY j.id DESC"
        ),
        applications=query(
            "SELECT a.id, a.status, j.title, w.name AS worker FROM applications a"
            " JOIN jobs j ON j.id=a.job_id JOIN workers w ON w.id=a.worker_id ORDER BY a.id DESC"),
    )


@admin_bp.route("/<any(farmers, workers):table>/<int:item_id>/toggle", methods=["POST"])
@login_required("admin")
def toggle_user(table, item_id):
    if not execute(f"UPDATE {table} SET is_active = 1 - is_active WHERE id=%s", (item_id,)):
        abort(404)
    return done(True, "Account status updated.")


@admin_bp.route("/jobs/<int:item_id>/toggle", methods=["POST"])
@login_required("admin")
def toggle_job(item_id):
    job = query("SELECT id, status, job_date FROM jobs WHERE id=%s", (item_id,), one=True)
    if not job:
        abort(404)
    if job["status"] == "closed" and job["job_date"] < date.today():
        return done(False, "Cannot reopen a job with a past work date.")
    new_status = "closed" if job["status"] == "open" else "open"
    execute("UPDATE jobs SET status=%s WHERE id=%s", (new_status, item_id))
    return done(True, "Job status updated.")


@admin_bp.route("/<any(farmers, workers, jobs, applications):table>/<int:item_id>/delete", methods=["POST"])
@login_required("admin")
def delete(table, item_id):
    # "table" can only be one of the four names listed in the route above
    if not execute(f"DELETE FROM {table} WHERE id=%s", (item_id,)):
        abort(404)
    return done(True, "Record deleted.")


@admin_bp.route("/applications/<int:item_id>/<status>", methods=["POST"])
@login_required("admin")
def update_application(item_id, status):
    return done(*set_application_status(item_id, status))
