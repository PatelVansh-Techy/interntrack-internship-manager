# InternTrack — Internship Application Manager

A responsive student portfolio app for organising internship applications. Built with Python, Flask, SQLite, Jinja, HTML, CSS and JavaScript.

## Features
- Add, edit and delete applications.
- Track Applied, Shortlisted, Interview, Rejected and Offer stages.
- Dashboard metrics for applications, interviews, shortlists and offers.
- Search by company/role and filter by status.
- Follow-up dates with due/overdue reminders.
- Store location, job link and notes.
- Responsive layout; SQLite database is created automatically.

## Run on macOS
1. Install Python 3.10+.
2. `cd interntrack-internship-manager`
3. Create environment: `python3 -m venv .venv`
4. Activate: `source .venv/bin/activate`
5. Install: `pip install -r requirements.txt`
6. Run: `python app.py`
7. Open http://127.0.0.1:5000

## Tests
Run `pytest -q`. Tests use a temporary SQLite database.

## Structure
```
app.py
templates/       Flask/Jinja pages
static/css/      Responsive styles
static/js/       Small UI interactions
tests/           pytest tests
requirements.txt
```

## Learning outcomes
Flask routing, GET/POST forms, Jinja templates, SQLite CRUD, parameterised SQL, validation, flash messages, responsive CSS and automated tests.

## Scope
This is a local single-user starter app. It does not currently provide accounts, cloud sync, email notifications or calendar integration. Before deployment, set a strong SECRET_KEY, disable debug mode and use a production WSGI server.

Add your own screenshots and a short walkthrough after running and testing the app locally.
