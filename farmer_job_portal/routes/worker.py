"""Worker module: browse and search jobs, apply, check status."""
import pymysql
from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from db import execute, query
from helpers import login_required

worker_bp = Blueprint("worker", __name__, url_prefix="/worker")


@worker_bp.route("/jobs")
@login_required("worker")
def dashboard():
    location = request.args.get("location", "").strip()[:100]
    sql = (
        "SELECT j.*, f.name AS farmer, a.status AS my_status,"
        " (SELECT COUNT(*) FROM applications x WHERE x.job_id=j.id AND x.status='accepted') AS filled"
        " FROM jobs j JOIN farmers f ON f.id=j.farmer_id"
        " LEFT JOIN applications a ON a.job_id=j.id AND a.worker_id=%s"
        " WHERE j.status='open' AND j.job_date >= CURDATE() AND f.is_active=1"
    )
    params = [session["user_id"]]
    if location:
        # Escape SQL LIKE wildcards so literal % or _ in search text are matched safely
        safe_loc = location.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        sql += " AND j.location LIKE %s ESCAPE '\\\\'"
        params.append(f"%{safe_loc}%")
    jobs = query(sql + " ORDER BY j.job_date", params)
    return render_template("worker/jobs.html", jobs=jobs, location=location)


@worker_bp.route("/apply/<int:job_id>", methods=["POST"])
@login_required("worker")
def apply(job_id):
    job = query(
        "SELECT j.workers_needed,"
        " (SELECT COUNT(*) FROM applications x WHERE x.job_id=j.id AND x.status='accepted') AS filled"
        " FROM jobs j JOIN farmers f ON f.id=j.farmer_id"
        " WHERE j.id=%s AND j.status='open' AND j.job_date >= CURDATE() AND f.is_active=1",
        (job_id,), one=True,
    )
    if not job or job["filled"] >= job["workers_needed"]:
        flash("This job is no longer available.", "error")
    else:
        try:
            execute("INSERT INTO applications (job_id, worker_id) VALUES (%s,%s)", (job_id, session["user_id"]))
            flash("Application sent to the farmer.", "success")
        except pymysql.err.IntegrityError:
            flash("You have already applied for this job.", "error")
    return redirect(url_for("worker.dashboard"))


@worker_bp.route("/applications")
@login_required("worker")
def applications():
    rows = query(
        "SELECT a.status, a.applied_at, j.title, j.location, j.salary, j.job_date,"
        " f.name AS farmer, f.phone AS farmer_phone"
        " FROM applications a JOIN jobs j ON j.id=a.job_id JOIN farmers f ON f.id=j.farmer_id"
        " WHERE a.worker_id=%s ORDER BY a.id DESC",
        (session["user_id"],),
    )
    return render_template("worker/applications.html", applications=rows)
