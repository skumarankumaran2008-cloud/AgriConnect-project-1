"""Farmer module: post jobs, view applications, accept or reject."""
from datetime import date

from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for

from db import execute, query
from helpers import login_required, set_application_status, validate_job

farmer_bp = Blueprint("farmer", __name__, url_prefix="/farmer")
FIELDS = ("title", "location", "salary", "job_date", "workers_needed", "description")


@farmer_bp.route("/dashboard")
@login_required("farmer")
def dashboard():
    jobs = query(
        "SELECT j.*, COUNT(a.id) AS applied, COALESCE(SUM(a.status='accepted'), 0) AS accepted"
        " FROM jobs j LEFT JOIN applications a ON a.job_id = j.id"
        " WHERE j.farmer_id=%s GROUP BY j.id ORDER BY j.id DESC",
        (session["user_id"],),
    )
    return render_template("farmer/dashboard.html", jobs=jobs)


@farmer_bp.route("/post-job", methods=["GET", "POST"])
@login_required("farmer")
def post_job():
    form = {}
    if request.method == "POST":
        form = {f: request.form.get(f, "").strip() for f in FIELDS}
        errors = validate_job(form)
        if not errors:
            execute(
                "INSERT INTO jobs (farmer_id, title, location, salary, job_date, workers_needed, description)"
                " VALUES (%s,%s,%s,%s,%s,%s,%s)",
                (session["user_id"], *[form[f] for f in FIELDS]),
            )
            flash("Job posted successfully.", "success")
            return redirect(url_for("farmer.dashboard"))
        for error in errors:
            flash(error, "error")
    return render_template("farmer/post_job.html", form=form, today=date.today().isoformat())


@farmer_bp.route("/job/<int:job_id>/toggle", methods=["POST"])
@login_required("farmer")
def toggle_job(job_id):
    job = query(
        "SELECT id, status, job_date FROM jobs WHERE id=%s AND farmer_id=%s",
        (job_id, session["user_id"]),
        one=True,
    )
    if not job:
        abort(404)
    if job["status"] == "closed" and job["job_date"] < date.today():
        flash("Cannot reopen a job with a past work date.", "error")
        return redirect(url_for("farmer.dashboard"))
    new_status = "closed" if job["status"] == "open" else "open"
    execute("UPDATE jobs SET status=%s WHERE id=%s AND farmer_id=%s", (new_status, job_id, session["user_id"]))
    flash("Job status updated.", "success")
    return redirect(url_for("farmer.dashboard"))


@farmer_bp.route("/job/<int:job_id>/delete", methods=["POST"])
@login_required("farmer")
def delete_job(job_id):
    if not execute("DELETE FROM jobs WHERE id=%s AND farmer_id=%s", (job_id, session["user_id"])):
        abort(404)
    flash("Job deleted.", "success")
    return redirect(url_for("farmer.dashboard"))


@farmer_bp.route("/applications")
@login_required("farmer")
def applications():
    rows = query(
        "SELECT a.id, a.status, a.applied_at, j.title, j.job_date,"
        " w.name AS worker, w.phone, w.location AS worker_location"
        " FROM applications a JOIN jobs j ON j.id=a.job_id JOIN workers w ON w.id=a.worker_id"
        " WHERE j.farmer_id=%s ORDER BY a.id DESC",
        (session["user_id"],),
    )
    return render_template("farmer/applications.html", applications=rows)


@farmer_bp.route("/application/<int:app_id>/<status>", methods=["POST"])
@login_required("farmer")
def update_application(app_id, status):
    ok, message = set_application_status(app_id, status, session["user_id"])
    flash(message, "success" if ok else "error")
    return redirect(url_for("farmer.applications"))
