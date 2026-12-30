"""Create the admin account (or reset its password). Run: python create_admin.py"""
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash

load_dotenv()
from db import connect  # noqa: E402

username = input("Admin username [admin]: ").strip() or "admin"
password = input("Admin password (min 8 characters, visible while typing): ")
if len(password) < 8:
    raise SystemExit("Password is too short. Nothing was saved.")

db = connect()
with db.cursor() as cur:
    cur.execute(
        "INSERT INTO admins (username, password_hash) VALUES (%s,%s)"
        " ON DUPLICATE KEY UPDATE password_hash=VALUES(password_hash)",
        (username, generate_password_hash(password)),
    )
db.commit()
db.close()
print(f"Admin '{username}' is ready.")
