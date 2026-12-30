# Farmer Job Portal

A responsive green-and-white web application connecting farmers who need agricultural workers with people looking for farm jobs. Built with **HTML, CSS, JavaScript, Python Flask, and MySQL**. All tools are free; no AI features are used.

## 1. Folder Structure

```
farmer_job_portal/
├── app.py              Starts the Flask app, CSRF protection, error pages, home route
├── db.py               MySQL connection and parameterized query helpers
├── helpers.py          Role-based login check, form validation, accept/reject locking
├── create_admin.py     CLI script to create or reset an admin account
├── requirements.txt    Python packages (Flask, PyMySQL, python-dotenv, cryptography)
├── .env.example        Template for environment variables (copy to .env)
├── database/
│   └── schema.sql      Creates the database and all 5 MySQL tables
├── routes/
│   ├── __init__.py
│   ├── auth.py         Register, login, and logout for all roles
│   ├── farmer.py       Post jobs, toggle/delete jobs, view and accept/reject applications
│   ├── worker.py       Browse/search jobs, apply, view application status
│   └── admin.py        Manage farmers, workers, jobs, and applications
├── templates/          Jinja2 HTML templates
│   ├── base.html       Shared navbar, flash messages, footer
│   ├── home.html       Landing page with live stats and login buttons
│   ├── login.html      Login form for farmer, worker, or admin
│   ├── register.html   Registration form for farmer or worker
│   ├── macros.html     Reusable CSRF-protected POST action button
│   ├── error.html      Friendly 400/403/404/500 error page
│   ├── farmer/         dashboard.html, post_job.html, applications.html
│   ├── worker/         jobs.html, applications.html
│   └── admin/          dashboard.html
└── static/
    ├── css/style.css   Responsive green-and-white theme
    └── js/main.js      Mobile menu, delete confirm, password/date checks, double-submit guard
```

## 2. Database Tables (`database/schema.sql`)

| Table | Purpose |
|-------|---------|
| `farmers` | Registered farmer accounts (hashed passwords, unique 10-digit phone, `is_active`) |
| `workers` | Registered worker accounts (hashed passwords, unique 10-digit phone, `is_active`) |
| `admins` | Admin accounts (hashed passwords, unique username) |
| `jobs` | Jobs posted by farmers (`salary`, `job_date`, `workers_needed`, `status`) |
| `applications` | Worker applications (`UNIQUE (job_id, worker_id)` prevents duplicates) |

All foreign keys use `ON DELETE CASCADE`, so deleting a farmer removes their jobs and applications, and deleting a job or worker removes related applications.

## 3. Installation

1. Install **Python 3.10 or newer** (on Windows, tick **"Add Python to PATH"**).
2. Install **MySQL Community Server** (with MySQL Workbench) and note your `root` password.
   - Alternative: **XAMPP** (start MySQL from the XAMPP Control Panel; the default `root` password is usually empty).
3. Install **VS Code** and the **Python** extension.

## 4. Run in VS Code

1. Open VS Code and choose **File > Open Folder** > `farmer_job_portal`.
2. Open **Terminal > New Terminal** and run:

   ```bash
   # Windows (Command Prompt)
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   copy .env.example .env
   ```

   ```bash
   # macOS / Linux
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env
   ```

   > If PowerShell blocks `venv\Scripts\activate`, switch the VS Code terminal dropdown to **Command Prompt**.

3. Edit `.env` and fill in your values:
   - `DB_PASSWORD`: your MySQL root password (leave blank after `=` for default XAMPP).
   - `SECRET_KEY`: replace with a long random string.
   - `FLASK_DEBUG`: keep `0` for normal use, or set `1` while debugging.
4. Create the database and tables:
   - **MySQL Workbench**: open `database/schema.sql` and click the lightning icon to run it.
   - **XAMPP / phpMyAdmin**: open **Import**, choose `database/schema.sql`, and click **Go**.
   - **Command line**: `mysql -u root -p < database/schema.sql`
5. Create the admin account and start the website:

   ```bash
   python create_admin.py
   python app.py
   ```

6. Open **http://127.0.0.1:5000** in your browser.

## 5. Manual Test Cases

Use a normal browser window for the Farmer and an Incognito/Private window for the Worker (or Admin).

| # | Test Case | Expected Result |
|---|-----------|-----------------|
| 1 | Register a farmer (mobile `9876543210`, password `farm1234`) | "Registration successful. Please log in." |
| 2 | Register the same mobile number again | "This mobile number is already registered." |
| 3 | Try invalid phone (`1234567890`) or weak password (`abcdefgh`) | Browser and/or server shows clear error message |
| 4 | Log in with wrong password | "Wrong login details. Please try again." |
| 5 | Farmer tries to post a job with a past date | Blocked by browser `min` date and server validation |
| 6 | Farmer posts a job needing `1` worker with future date | Job appears under **My Jobs** with `0 of 1 accepted` |
| 7 | Register and log in two workers | Both see the open job in **Find Jobs** |
| 8 | Search the job's location, then search an unmatched location | Matching job shown, then "No jobs found." |
| 9 | Both workers apply for the job | Both see status `pending` in **My Applications** |
| 10 | Worker tries to apply to the same job again (via POST) | "You have already applied for this job." |
| 11 | Farmer accepts the first worker | First worker sees `accepted` and the farmer's mobile number |
| 12 | Farmer tries to accept the second worker | "All worker places for this job are already filled." |
| 13 | Farmer rejects the second worker | Second worker sees status `rejected` |
| 14 | Farmer closes a past-date job and tries to reopen it | "Cannot reopen a job with a past work date." |
| 15 | Admin logs in, blocks a worker | Blocked worker is logged out and cannot log back in |
| 16 | Admin deletes a job | Job and its applications are removed via `ON DELETE CASCADE` |
| 17 | Open `/farmer/dashboard` while logged out (or as a worker) | Redirected to farmer login page |
| 18 | Submit a POST request without a valid `csrf_token` | HTTP 400 error page ("Your form has expired...") |
| 19 | Narrow browser window below `700px` | Navbar collapses to the `☰` menu button |

## 6. Security Highlights

- **Password hashing**: `werkzeug.security.generate_password_hash` / `check_password_hash`.
- **Role-based sessions**: `@login_required(role)` checks both session role and active DB record on every protected route; `session.clear()` runs on login and logout.
- **SQL injection protection**: all user input is passed via parameterized `%s` queries in PyMySQL; dynamic table/column names use strict allowlists. `LIKE` wildcards (`%`, `_`, `\`) are escaped in worker location searches.
- **CSRF protection**: every POST form includes a session-bound `csrf_token` checked in `app.before_request` using `secrets.compare_digest`.
- **No extra accepted workers**: `set_application_status()` uses a database transaction with `SELECT ... FOR UPDATE` row locking before counting accepted rows and updating status.
- **Secrets in `.env`**: database password and Flask `SECRET_KEY` are loaded via `python-dotenv` (never hardcoded).

## 7. Common Errors

- `Access denied for user` — wrong `DB_USER` or `DB_PASSWORD` in `.env`.
- `Can't connect to MySQL server` — MySQL service is not started.
- `Unknown database` / `Table doesn't exist` — run `database/schema.sql`.
- `No module named ...` — activate `venv`, then run `pip install -r requirements.txt`.
- `Port 5000 already in use` — stop the other running `python app.py` terminal.

## Note

This is a local college mini project. Before deploying publicly, add rate limiting on login, HTTPS (`SESSION_COOKIE_SECURE = True`), a strong fixed `SECRET_KEY`, and a production WSGI server (e.g., Gunicorn or Waitress).
