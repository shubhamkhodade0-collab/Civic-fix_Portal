print("APP.PY IS RUNNING")
import csv
from flask import Flask, request, render_template, session, redirect, url_for
from datetime import datetime
import os
from werkzeug.utils import secure_filename
from flask import send_from_directory
from flask import jsonify


app = Flask(__name__)
app.secret_key = "supersecretkey"

@app.route("/uploads/<path:filename>")
def uploaded_file(filename):
    return send_from_directory(UPLOAD_DIR, filename)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/report-pothole", methods=["POST"])
def report_pothole():
    data = request.form
    files = request.files.getlist("attachments")

    location = data.get("location")
    description = data.get("description")
    severity = data.get("severity")

    # 🔹 Generate Unique Report ID
    report_id = "CF-" + datetime.now().strftime("%Y%m%d%H%M%S")

    saved_files = []
    for f in files:
        if f.filename:
            filename = datetime.now().strftime("%Y%m%d%H%M%S_") + secure_filename(f.filename)
            f.save(os.path.join(UPLOAD_DIR, filename))
            saved_files.append(filename)

    os.makedirs("data", exist_ok=True)
    csv_path = "data/reports.csv"
    file_exists = os.path.exists(csv_path)

    with open(csv_path, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        if not file_exists:
            writer.writerow(["report_id","type","location","description","severity","files","status"])

        writer.writerow([
            report_id,
            "pothole",
            location,
            description,
            severity,
            ", ".join(saved_files),
            "pending"
        ])

    
    return jsonify({"report_id": report_id})



@app.route("/request-overbridge", methods=["POST"])
def request_overbridge():
    data = request.form
    files = request.files.getlist("attachments")

    report_id = "CF-" + datetime.now().strftime("%Y%m%d%H%M%S")

    saved_files = []
    for f in files:
        if f.filename:
            filename = datetime.now().strftime("%Y%m%d%H%M%S_") + secure_filename(f.filename)
            f.save(os.path.join(UPLOAD_DIR, filename))
            saved_files.append(filename)

    os.makedirs("data", exist_ok=True)
    csv_path = "data/reports.csv"
    file_exists = os.path.exists(csv_path)

    with open(csv_path, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        if not file_exists:
            writer.writerow(["report_id","type","location","description","severity","files","status"])

        writer.writerow([
            report_id,
            "overbridge",
            data.get("location"),
            data.get("description"),
            "N/A",
            ", ".join(saved_files),
            "pending"
        ])

    return jsonify({"report_id": report_id})





@app.route("/admin")
def admin_dashboard():
    if not session.get("admin"):
        return redirect("/admin-login")

    reports = []
    csv_path = "data/reports.csv"

    if os.path.exists(csv_path):
        with open(csv_path, newline="", encoding="utf-8") as file:
            reader = csv.reader(file)
            next(reader, None)  # skip header

            for row in reader:
                print("ROW READ:", row)
                if len(row) < 6:
                    print("SKIPPED ROW (too short):", row)
                    continue  # skip broken rows safely

                report = {
                    "report_id": row[0],
                    "type": row[1] if len(row) > 1 else "",
                    "location": row[2] if len(row) > 2 else "",
                    "description": row[3] if len(row) > 3 else "",
                    "severity": row[4] if len(row) > 4 else "",
                    "image": row[5] if len(row) > 5 else "",
                    "status": row[6] if len(row) > 6 else "pending"
                }

                reports.append(report)

    return render_template("admin.html", reports=reports)





@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if username == "Admin" and password == "Admin@2026":
            session["admin"] = True
            return redirect("/admin")
        else:
            return "Invalid credentials"

    return render_template("admin_login.html")

@app.route("/delete/<report_id>")
def delete_report(report_id):
    if not session.get("admin"):
        return redirect("/admin-login")

    csv_path = "data/reports.csv"

    if not os.path.exists(csv_path):
        return redirect("/admin")

    with open(csv_path, newline="", encoding="utf-8") as file:
        rows = list(csv.reader(file))

    if len(rows) <= 1:
        return redirect("/admin")

    header = rows[0]
    data = rows[1:]

    new_data = []
    for row in data:
        if row[0] != report_id:
            new_data.append(row)

    with open(csv_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(header)
        writer.writerows(new_data)

    return redirect("/admin")



@app.route("/logout")
def logout():
    session.pop("admin", None)
    return redirect("/")


@app.route("/update-status/<report_id>/<status>")
def update_status(report_id, status):
    if not session.get("admin"):
        return redirect("/admin-login")

    csv_path = "data/reports.csv"

    with open(csv_path, newline="", encoding="utf-8") as file:
        rows = list(csv.reader(file))

    header = rows[0]
    data = rows[1:]

    for row in data:
        if row[0] == report_id:  # match report_id column
            if len(row) < 7:
                row.append(status)
            else:
                row[6] = status
            break

    with open(csv_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(header)
        writer.writerows(data)

    return redirect("/admin")


@app.route("/status")
def check_status():
    report_id = request.args.get("id")

    if not report_id:
        return render_template("status.html")

    csv_path = "data/reports.csv"

    if not os.path.exists(csv_path):
        return render_template("status.html", error="No reports found")

    with open(csv_path, newline="", encoding="utf-8") as file:
        reader = list(csv.reader(file))

    for row in reader[1:]:  # skip header
        if row[0] == report_id:
            report = {
                "report_id": row[0],
                "type": row[1],
                "location": row[2],
                "description": row[3],
                "severity": row[4],
                "image": row[5],
                "status": row[6] if len(row) > 6 else "pending"
            }
            return render_template("status.html", report=report)

    return render_template("status.html", error="Report not found")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
