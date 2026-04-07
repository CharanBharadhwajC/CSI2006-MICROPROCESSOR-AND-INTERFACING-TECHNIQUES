import hashlib
import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
USER_FILE = os.path.join(BASE_DIR, "users.json")

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def load_users():
    if os.path.exists(USER_FILE):
        try:
            with open(USER_FILE, "r") as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_users(users):
    with open(USER_FILE, "w") as f:
        json.dump(users, f, indent=4)

users = load_users()

if "admin" not in users:
    users["admin"] = {
        "id": "A0001",
        "password": hash_password("admin123"),
        "role": "ADMIN"
    }
    save_users(users)

def get_username_by_id(user_id):
    for username, data in users.items():
        if data["id"] == user_id:
            return username
    return "Unknown"