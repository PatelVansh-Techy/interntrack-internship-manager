# InternTrack — Internship Application Manager

A responsive student portfolio app for organising internship applications. Built with Python, Flask, SQLite, Jinja, HTML, CSS and JavaScript.

## Features
- Add, edit and delete applications.
- Track Saved, Applied, Shortlisted, Interview, Rejected and Offer stages.
- Dashboard metrics for total applications, interviews, shortlists and offers.
- Search by company or role; filter by status.
- Follow-up dates with due/overdue reminders.
- Save location, job link and personal notes.
- Responsive layout; SQLite database is created automatically.

## Run on macOS
1. Install Python 3.10+.
2. `cd interntrack-internship-manager`
3. `python3 -m venv .venv`
4. `source .venv/bin/activate`
5. `pip install -r requirements.txt`
6. `python app.py`
7. Open http://127.0.0.1:5000

## Tests
Run `pytest -q`. Tests use a temporary SQLite database.

## Learning outcomes
Flask routing, GET/POST forms, Jinja templates, SQLite CRUD, parameterised SQL, validation, flash messages, responsive CSS and automated tests.

## Scope
This is a local single-user starter app. It does not include accounts, cloud sync, email notifications or calendar integration. Before deployment, set a strong SECRET_KEY, disable debug mode and use a production WSGI server.

Add your own screenshots and a short walkthrough after running and testing the app locally.
