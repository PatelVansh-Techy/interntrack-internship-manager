"""InternTrack: a small Flask app for tracking internship applications."""
from datetime import date, datetime
import os
import sqlite3
from flask import Flask, abort, flash, redirect, render_template, request, url_for

STATUSES = ["Saved", "Applied", "Shortlisted", "Interview", "Rejected", "Offer"]


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-only-change-me"),
        DATABASE=os.environ.get("DATABASE_PATH", os.path.join(app.instance_path, "interntrack.sqlite3")),
    )
    if test_config:
        app.config.update(test_config)
    os.makedirs(app.instance_path, exist_ok=True)

    def connect_db():
        db = sqlite3.connect(app.config["DATABASE"])
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        return db

    def init_db():
        with connect_db() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company TEXT NOT NULL,
                role TEXT NOT NULL,
                location TEXT NOT NULL DEFAULT '',
                job_url TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'Saved',
                applied_on TEXT NOT NULL DEFAULT '',
                follow_up TEXT NOT NULL DEFAULT '',
                notes TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL
            )""")

    with app.app_context():
        init_db()

    def clean_form(form):
        fields = ["company", "role", "location", "job_url", "status", "applied_on", "follow_up", "notes"]
        data = {key: (form.get(key) or "").strip() for key in fields}
        errors = []
        if not data["company"]:
            errors.append("Company name is required.")
        if not data["role"]:
            errors.append("Role title is required.")
        if data["status"] not in STATUSES:
            errors.append("Choose a valid application status.")
        for field in ("applied_on", "follow_up"):
            if data[field]:
                try:
                    datetime.strptime(data[field], "%Y-%m-%d")
                except ValueError:
                    errors.append(f"{field.replace('_', ' ').title()} must be a valid date.")
        if data["job_url"] and not data["job_url"].startswith(("https://", "http://")):
            errors.append("Job link must start with http:// or https://.")
        return data, errors

    @app.get("/")
    def dashboard():
        query = request.args.get("q", "").strip()
        status = request.args.get("status", "").strip()
        sql = "SELECT * FROM applications WHERE 1=1"
        params = []
        if query:
            sql += " AND (company LIKE ? OR role LIKE ? OR location LIKE ?)"
            term = f"%{query}%"
            params.extend([term, term, term])
        if status in STATUSES:
            sql += " AND status = ?"
            params.append(status)
        sql += " ORDER BY CASE WHEN follow_up = '' THEN 1 ELSE 0 END, follow_up ASC, created_at DESC"
        with connect_db() as db:
            applications = db.execute(sql, params).fetchall()
            counts = {row["status"]: row["total"] for row in db.execute(
                "SELECT status, COUNT(*) AS total FROM applications GROUP BY status").fetchall()}
            total = db.execute("SELECT COUNT(*) FROM applications").fetchone()[0]
        today = date.today().isoformat()
        followups = sum(1 for item in applications if item["follow_up"] and item["follow_up"] <= today
                        and item["status"] not in ("Rejected", "Offer"))
        return render_template("dashboard.html", applications=applications, statuses=STATUSES,
                               counts=counts, total=total, followups=followups, query=query,
                               selected_status=status, today=today)

    @app.route("/applications/new", methods=["GET", "POST"])
    def new_application():
        if request.method == "POST":
            data, errors = clean_form(request.form)
            if errors:
                for error in errors:
                    flash(error, "error")
                return render_template("application_form.html", application=data, statuses=STATUSES,
                                       page_title="Add application"), 400
            keys = ["company", "role", "location", "job_url", "status", "applied_on", "follow_up", "notes"]
            with connect_db() as db:
                db.execute("""INSERT INTO applications
                    (company, role, location, job_url, status, applied_on, follow_up, notes, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (*[data[k] for k in keys], datetime.utcnow().isoformat(timespec="seconds")))
            flash("Application added successfully.", "success")
            return redirect(url_for("dashboard"))
        return render_template("application_form.html", application={}, statuses=STATUSES,
                               page_title="Add application")

    @app.route("/applications/<int:application_id>/edit", methods=["GET", "POST"])
    def edit_application(application_id):
        with connect_db() as db:
            existing = db.execute("SELECT * FROM applications WHERE id = ?", (application_id,)).fetchone()
        if existing is None:
            abort(404)
        if request.method == "POST":
            data, errors = clean_form(request.form)
            if errors:
                for error in errors:
                    flash(error, "error")
                return render_template("application_form.html", application=data, statuses=STATUSES,
                                       page_title="Edit application"), 400
            keys = ["company", "role", "location", "job_url", "status", "applied_on", "follow_up", "notes"]
            with connect_db() as db:
                db.execute("""UPDATE applications SET company=?, role=?, location=?, job_url=?, status=?,
                    applied_on=?, follow_up=?, notes=? WHERE id=?""",
                    (*[data[k] for k in keys], application_id))
            flash("Application updated.", "success")
            return redirect(url_for("dashboard"))
        return render_template("application_form.html", application=existing, statuses=STATUSES,
                               page_title="Edit application")

    @app.post("/applications/<int:application_id>/delete")
    def delete_application(application_id):
        with connect_db() as db:
            cursor = db.execute("DELETE FROM applications WHERE id = ?", (application_id,))
        if cursor.rowcount == 0:
            abort(404)
        flash("Application deleted.", "success")
        return redirect(url_for("dashboard"))

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("404.html"), 404

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
