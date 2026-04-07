import hashlib
import json
import os

# ---------------- PATH ----------------
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
USER_FILE = os.path.join(BASE_DIR, "users.json")


# ---------------- HASH ----------------
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


# ---------------- LOAD USERS ----------------
def load_users():
    if os.path.exists(USER_FILE):
        try:
            with open(USER_FILE, "r") as f:
                return json.load(f)
        except:
            return {}
    return {}


# ---------------- SAVE USERS ----------------
def save_users(users):
    with open(USER_FILE, "w") as f:
        json.dump(users, f, indent=4)


# ---------------- INIT USERS ----------------
users = load_users()

# Ensure admin always exists
if "admin" not in users:
    users["admin"] = {
        "id": "A0001",
        "password": hash_password("admin123"),
        "role": "ADMIN"
    }
    save_users(users)


# ---------------- HELPER ----------------
def get_username_by_id(user_id):
    for username, data in users.items():
        if data["id"] == user_id:
            return username
    return "Unknown"