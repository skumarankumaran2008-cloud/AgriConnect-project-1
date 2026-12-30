# AgriConnect – Farmer Job Portal

AgriConnect is a college web development project connecting farmers who need agricultural workers with people looking for farm jobs. It is built with **HTML, CSS, JavaScript, Python Flask, and MySQL**.

## Repository Structure

```text
AgriConnect-project-1/
├── README.md
├── .gitignore
├── agriconnect/              # Static HTML/CSS/JS frontend prototype
│   ├── index.html            # Home page
│   ├── about.html            # About page
│   ├── login.html            # Login page (demo UI)
│   ├── register.html         # Registration page (demo UI)
│   ├── styles.css            # Responsive styling
│   ├── app.js                # Client-side interactions
│   └── images/               # Hero and about images
└── farmer_job_portal/        # Full-stack Python Flask + MySQL app
    ├── app.py                # Flask entry point, CSRF protection, error pages
    ├── db.py                 # MySQL connection and parameterized query helpers
    ├── helpers.py            # Role auth decorator, validation, row-locked accept/reject
    ├── create_admin.py       # CLI script to create/reset the admin account
    ├── requirements.txt      # Python dependencies
    ├── .env.example          # Environment variable template (copy to .env)
    ├── database/
    │   ├── schema.sql        # MySQL database and table structure (5 tables)
    │   └── sample_data.sql   # Optional fictional sample records
    ├── routes/               # Blueprints: auth, farmer, worker, admin
    ├── templates/            # Jinja2 HTML templates
    └── static/               # CSS and JavaScript assets
```

## Features

### Farmer Module
- Register and log in securely with a 10-digit mobile number and hashed password.
- Post new farm jobs with title, location, daily salary, work date, workers needed, and description.
- View posted jobs, open/close job listings, or delete jobs.
- Review worker applications and accept or reject them (with database row locking so accepted workers never exceed `workers_needed`).

### Worker Module
- Register and log in securely with a 10-digit mobile number and hashed password.
- Browse open farm jobs and search/filter by location.
- Apply to jobs (duplicate applications prevented by a unique database constraint).
- Track application status (`pending`, `accepted`, `rejected`) and see the farmer's contact details once accepted.

### Admin Module
- Secure admin login (account created via CLI script `create_admin.py`).
- View and manage farmers, workers, jobs, and applications.
- Block or unblock farmer/worker accounts (blocked users are logged out immediately).
- Delete jobs or accept/reject applications when moderation is needed.

## Security Highlights
- Password hashing via `werkzeug.security`.
- Secrets (`DB_PASSWORD`, `SECRET_KEY`) loaded from `.env` using `python-dotenv`.
- Parameterized SQL queries to prevent SQL injection.
- Session-bound CSRF token verification on every `POST` request.
- Role-based access control (`@login_required(role)`).

## Setup Steps

### 1. Run the Full-Stack Flask + MySQL App (`farmer_job_portal/`)

**Prerequisites:** Python 3.10+ and MySQL (MySQL Community Server or XAMPP).

```bash
cd farmer_job_portal

# Create and activate virtual environment (Windows Command Prompt)
python -m venv venv
venv\Scripts\activate

# (On macOS / Linux, use:)
# python3 -m venv venv
# source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template and fill in your local MySQL password & secret key
copy .env.example .env      # macOS/Linux: cp .env.example .env
```

Edit `.env` with your local values:
- `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`
- `SECRET_KEY` (a long random string)
- `FLASK_DEBUG` (`0` normally, `1` for local debugging)

Create the database and tables:
```bash
mysql -u root -p < database/schema.sql
```
*(Optional)* Load fictional sample records:
```bash
mysql -u root -p < database/sample_data.sql
```

Create an admin account and start the server:
```bash
python create_admin.py
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

For detailed test cases and troubleshooting, see [`farmer_job_portal/README.md`](farmer_job_portal/README.md).

### 2. Preview the Static Frontend (`agriconnect/`)
Open `agriconnect/index.html` directly in a browser, or serve it locally:
```bash
cd agriconnect
python -m http.server 8000
```
Then open **http://127.0.0.1:8000**.

## Deployment

### Static Site (`agriconnect/`) on GitHub Pages
A GitHub Actions workflow is included at [`.github/workflows/pages.yml`](.github/workflows/pages.yml).

1. Go to your repository on GitHub → **Settings** → **Pages**.
2. Under **Build and deployment → Source**, choose **GitHub Actions**.
3. Open the **Actions** tab and run **Deploy agriconnect to GitHub Pages** (it also runs automatically on future pushes to `main` touching `agriconnect/`).
4. Once green, your live site will be available at:
   `https://skumarankumaran2008-cloud.github.io/AgriConnect-project-1/`

### Full-Stack Flask + MySQL App (`farmer_job_portal/`)
Deployment configs are included for **Render** (`render.yaml`) and **Railway / Procfile hosts** (`farmer_job_portal/Procfile`, `gunicorn` in `farmer_job_portal/requirements.txt`).

1. **Create a hosted MySQL database** (for example on Railway MySQL, Aiven, or TiDB Cloud) and import `farmer_job_portal/database/schema.sql`.
2. **Deploy on Render** using [`render.yaml`](render.yaml):
   - Go to https://dashboard.render.com → **New** → **Blueprint** and select `skumarankumaran2008-cloud/AgriConnect-project-1`.
   - Render auto-configures `SECRET_KEY`, `FLASK_DEBUG=0`, and `SESSION_COOKIE_SECURE=1`.
   - Fill in `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, and `DB_NAME` with your hosted MySQL details.
   - *(On Railway instead: set the service root directory to `farmer_job_portal`, start command `gunicorn app:app`, and add the same environment variables.)*
3. **Create the admin account** once the database is connected:
   ```bash
   python create_admin.py
   ```
   (Run from the host's Shell tab, or locally with your hosted MySQL credentials in `.env`.)
