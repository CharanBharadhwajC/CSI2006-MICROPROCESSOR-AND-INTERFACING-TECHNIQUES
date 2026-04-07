from .models import users, save_users
import hashlib


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def register_user(username, password):
    if not username or not password:
        return None

    if username in users:
        return None

    user_id = f"U{1000 + len(users)}"

    users[username] = {
        "id": user_id,
        "password": hash_password(password),
        "role": "USER"
    }

    # 🔥 CRITICAL FIX: persist user
    save_users(users)

    return user_id


def authenticate(username, password):
    user = users.get(username)

    if not user:
        return None

    if user["password"] == hash_password(password):
        return {
            "id": user["id"],
            "role": user["role"],
            "username": username
        }

    return None