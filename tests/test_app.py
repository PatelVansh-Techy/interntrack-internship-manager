import pytest
from app import create_app


@pytest.fixture()
def client(tmp_path):
    app = create_app({
        "TESTING": True,
        "SECRET_KEY": "test-secret",
        "DATABASE": str(tmp_path / "test.sqlite3"),
    })
    return app.test_client()


def add_application(client, **overrides):
    data = {"company": "Acme", "role": "Python Intern", "location": "Remote",
            "job_url": "https://example.com/job", "status": "Applied",
            "applied_on": "2026-12-20", "follow_up": "2026-12-28", "notes": "Apply early"}
    data.update(overrides)
    return client.post("/applications/new", data=data, follow_redirects=True)


def test_dashboard_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Your applications" in response.data


def test_create_application(client):
    response = add_application(client)
    assert response.status_code == 200
    assert b"Application added successfully" in response.data
    assert b"Acme" in response.data
    assert b"Python Intern" in response.data


def test_required_fields_are_validated(client):
    response = add_application(client, company="")
    assert response.status_code == 400
    assert b"Company name is required" in response.data


def test_invalid_status_is_rejected(client):
    response = add_application(client, status="Hired")
    assert response.status_code == 400
    assert b"Choose a valid application status" in response.data


def test_search_and_status_filter(client):
    add_application(client, company="Acme Labs")
    add_application(client, company="Bright Future", status="Interview")
    response = client.get("/?q=Bright&status=Interview")
    assert b"Bright Future" in response.data
    assert b"Acme Labs" not in response.data


def test_edit_application(client):
    add_application(client)
    response = client.post("/applications/1/edit", data={
        "company": "Acme Updated", "role": "Backend Intern", "status": "Shortlisted"
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Application updated" in response.data
    assert b"Acme Updated" in response.data


def test_delete_application(client):
    add_application(client)
    response = client.post("/applications/1/delete", follow_redirects=True)
    assert response.status_code == 200
    assert b"Application deleted" in response.data
    assert b"Acme" not in response.data


def test_missing_application_returns_404(client):
    assert client.get("/applications/999/edit").status_code == 404
