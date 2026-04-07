import os
import json
import uuid
import shutil

BASE_PATH = "secure_storage/users"

# ---------------- STORE FILE ----------------
def store_file(user_id, record_type, encrypted_data, original_filename, mime_type):
    record_id = str(uuid.uuid4())[:8]

    record_path = os.path.join(BASE_PATH, user_id, record_type, record_id)
    os.makedirs(record_path, exist_ok=True)

    with open(os.path.join(record_path, "data.bin"), "wb") as f:
        f.write(encrypted_data)

    access_code = f"{user_id}_{record_id}"

    metadata = {
        "user_id": user_id,
        "record_type": record_type,
        "record_id": record_id,
        "access_code": access_code,
        "original_filename": original_filename,
        "mime_type": mime_type,
        "file_size": len(encrypted_data)
    }

    with open(os.path.join(record_path, "meta.json"), "w") as f:
        json.dump(metadata, f, indent=4)

    return access_code


# ---------------- LIST FILES FOR ONE USER ----------------
def list_user_files(user_id):
    records = []
    user_path = os.path.join(BASE_PATH, user_id)

    if not os.path.exists(user_path):
        return records

    for record_type in os.listdir(user_path):
        type_path = os.path.join(user_path, record_type)
        if not os.path.isdir(type_path):
            continue

        for record_id in os.listdir(type_path):
            meta_path = os.path.join(type_path, record_id, "meta.json")
            if os.path.exists(meta_path):
                with open(meta_path) as f:
                    records.append(json.load(f))

    return records


# ---------------- LIST FILES FOR ADMIN ----------------
def list_all_files():
    records = []

    if not os.path.exists(BASE_PATH):
        return records

    for user_id in os.listdir(BASE_PATH):
        user_path = os.path.join(BASE_PATH, user_id)
        if not os.path.isdir(user_path):
            continue

        for record_type in os.listdir(user_path):
            type_path = os.path.join(user_path, record_type)
            if not os.path.isdir(type_path):
                continue

            for record_id in os.listdir(type_path):
                meta_path = os.path.join(type_path, record_id, "meta.json")
                if os.path.exists(meta_path):
                    with open(meta_path) as f:
                        records.append(json.load(f))

    return records


# ---------------- GET FILE BY ACCESS CODE ----------------
def get_file_by_code(access_code):
    try:
        user_id, record_id = access_code.split("_", 1)
    except ValueError:
        return None

    user_path = os.path.join(BASE_PATH, user_id)
    if not os.path.exists(user_path):
        return None

    for record_type in os.listdir(user_path):
        record_path = os.path.join(user_path, record_type, record_id)
        data_path = os.path.join(record_path, "data.bin")
        meta_path = os.path.join(record_path, "meta.json")

        if os.path.exists(data_path) and os.path.exists(meta_path):
            with open(meta_path) as f:
                meta = json.load(f)

            return {
                "data_path": data_path,
                "metadata": meta,
                "record_path": record_path
            }

    return None


# ---------------- ADMIN DELETE ----------------
def delete_record(record_path):
    if os.path.exists(record_path):
        shutil.rmtree(record_path)
        return True
    return False
