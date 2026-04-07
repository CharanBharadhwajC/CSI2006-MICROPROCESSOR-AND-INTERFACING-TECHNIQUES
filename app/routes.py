from flask import (
    Blueprint, render_template, request, redirect,
    session, send_file, abort, current_app
)
from .auth import authenticate, register_user
from .encryption import xor_encrypt, xor_decrypt
from .storage import (
    store_file,
    list_user_files,
    list_all_files,
    get_file_by_code,
    delete_record
)
from .simulation import simulate_8086
from .models import get_username_by_id  # 🔥 NEW

import tempfile
import os
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

main = Blueprint("main", __name__)

# ---------------- AUTH ----------------
@main.route("/", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect("/dashboard")

    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if not username or not password:
            return render_template("login.html", error="Missing credentials")

        user = authenticate(username, password)

        if user:
            session["user_id"] = user["id"]
            session["role"] = user["role"]
            session["username"] = user["username"]
            return redirect("/dashboard")

        return render_template("login.html", error="Invalid credentials")

    return render_template("login.html")


@main.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect("/dashboard")

    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if not username or not password:
            return render_template("register.html", error="Missing username or password")

        user_id = register_user(username, password)

        if not user_id:
            return render_template("register.html", error="User already exists")

        return redirect("/")

    return render_template("register.html")


@main.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ---------------- DASHBOARD ----------------
@main.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/")

    user = {
        "id": session.get("user_id"),
        "role": session.get("role"),
        "username": session.get("username")
    }

    files = list_all_files() if user["role"] == "ADMIN" else list_user_files(user["id"])

    # 🔥 ADD USERNAME FOR ADMIN VIEW
    if user["role"] == "ADMIN":
        for f in files:
            f["username"] = get_username_by_id(f["user_id"])

    return render_template("dashboard.html", user=user, files=files)


# ---------------- UPLOAD ----------------
@main.route("/upload", methods=["GET", "POST"])
def upload():
    if "user_id" not in session:
        return redirect("/")

    if request.method == "POST":
        file = request.files.get("file")
        record_type = request.form.get("type")

        if not file or not record_type:
            return render_template("upload.html", error="Missing file or record type")

        encrypted_data = xor_encrypt(file.read())

        access_code = store_file(
            session["user_id"],
            record_type,
            encrypted_data,
            file.filename,
            file.mimetype
        )

        session["last_simulation"] = simulate_8086(len(encrypted_data), "UPLOAD")

        return render_template("upload.html", success=f"Access Code: {access_code}")

    return render_template("upload.html")


# ---------------- VIEW ----------------
@main.route("/view/<access_code>")
def view_file(access_code):
    if "user_id" not in session:
        return redirect("/")

    file_info = get_file_by_code(access_code)
    if not file_info:
        abort(404)

    meta = file_info["metadata"]

    if session["role"] != "ADMIN" and meta["user_id"] != session["user_id"]:
        abort(403)

    session["last_simulation"] = simulate_8086(meta["file_size"], "VIEW")

    with open(file_info["data_path"], "rb") as f:
        decrypted = xor_decrypt(f.read())

    temp = tempfile.NamedTemporaryFile(delete=False)
    temp.write(decrypted)
    temp.close()

    inline = meta["mime_type"].startswith("application/pdf")

    return send_file(
        temp.name,
        mimetype=meta["mime_type"],
        as_attachment=not inline,
        download_name=meta["original_filename"]
    )


# ---------------- DOWNLOAD ----------------
@main.route("/download/<access_code>")
def download_file(access_code):
    if "user_id" not in session:
        return redirect("/")

    file_info = get_file_by_code(access_code)
    if not file_info:
        abort(404)

    meta = file_info["metadata"]

    if session["role"] != "ADMIN" and meta["user_id"] != session["user_id"]:
        abort(403)

    session["last_simulation"] = simulate_8086(meta["file_size"], "DOWNLOAD")

    with open(file_info["data_path"], "rb") as f:
        decrypted = xor_decrypt(f.read())

    temp = tempfile.NamedTemporaryFile(delete=False)
    temp.write(decrypted)
    temp.close()

    return send_file(
        temp.name,
        mimetype=meta["mime_type"],
        as_attachment=True,
        download_name=meta["original_filename"]
    )


# ---------------- DELETE ----------------
@main.route("/delete/<access_code>", methods=["POST"])
def delete_file(access_code):
    if "user_id" not in session or session["role"] != "ADMIN":
        abort(403)

    file_info = get_file_by_code(access_code)
    if not file_info:
        abort(404)

    session["last_simulation"] = simulate_8086(
        file_info["metadata"]["file_size"], "DELETE"
    )

    delete_record(file_info["record_path"])
    return redirect("/dashboard")


# ---------------- ANALYSIS ----------------
@main.route("/analysis")
def analysis():
    if "user_id" not in session:
        return redirect("/")

    csv_file = os.path.join(
        os.path.dirname(current_app.root_path),
        "simulation_logs.csv"
    )

    if not os.path.exists(csv_file):
        return render_template("analysis.html", error="No simulation data available.")

    df = pd.read_csv(csv_file)

    df["operation"] = df["operation"].astype(str).str.upper()
    df["file_size"] = pd.to_numeric(df["file_size"], errors="coerce")
    df["execution_time_ms"] = pd.to_numeric(df["execution_time_ms"], errors="coerce")

    df = df.dropna(subset=["operation", "file_size", "execution_time_ms"])

    graph_dir = os.path.join(current_app.root_path, "static", "graphs")
    os.makedirs(graph_dir, exist_ok=True)

    graphs = []
    plt.close("all")

    upload_df = df[df["operation"] == "UPLOAD"]

    if not upload_df.empty:
        path = os.path.join(graph_dir, "upload_size_vs_time.png")

        plt.figure()
        plt.plot(upload_df["file_size"], upload_df["execution_time_ms"], marker="o")
        plt.xlabel("File Size (bytes)")
        plt.ylabel("Execution Time (ms)")
        plt.title("UPLOAD: File Size vs Execution Time")
        plt.grid(True)
        plt.tight_layout()
        plt.savefig(path)
        plt.close()

        graphs.append("graphs/upload_size_vs_time.png")

    avg = df.groupby("operation")["execution_time_ms"].mean()

    if not avg.empty:
        path = os.path.join(graph_dir, "operation_comparison.png")

        plt.figure()
        avg.plot(kind="bar")
        plt.xlabel("Operation")
        plt.ylabel("Average Execution Time (ms)")
        plt.title("Operation-wise Execution Time")
        plt.grid(axis="y")
        plt.tight_layout()
        plt.savefig(path)
        plt.close()

        graphs.append("graphs/operation_comparison.png")

    return render_template("analysis.html", graphs=graphs)


# ---------------- SIMULATION ----------------
@main.route("/simulation")
def simulation():
    if "user_id" not in session:
        return redirect("/")

    return render_template(
        "simulation.html",
        result=session.get("last_simulation")
    )