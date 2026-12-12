
import pytest
import app as student_app


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Use a separate temporary database for every test
    test_database = tmp_path / "test_students.db"

    monkeypatch.setattr(
        student_app,
        "DATABASE",
        str(test_database)
    )

    student_app.app.config["TESTING"] = True

    student_app.initialize_database()

    with student_app.app.test_client() as client:
        yield client


def test_view_students(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b"Student Management System" in response.data


def test_add_student(client):
    response = client.post(
        "/add",
        data={
            "name": "Ali Ahmed",
            "email": "ali@example.com",
            "course": "Software Engineering"
        },
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Ali Ahmed" in response.data
    assert b"ali@example.com" in response.data


def test_update_student(client):
    client.post(
        "/add",
        data={
            "name": "Ali Ahmed",
            "email": "ali@example.com",
            "course": "Software Engineering"
        }
    )

    response = client.post(
        "/update/1",
        data={
            "name": "Ali Khan",
            "email": "ali@example.com",
            "course": "DevOps Engineering"
        },
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Ali Khan" in response.data
    assert b"DevOps Engineering" in response.data


def test_delete_student(client):
    client.post(
        "/add",
        data={
            "name": "Ali Ahmed",
            "email": "ali@example.com",
            "course": "Software Engineering"
        }
    )

    response = client.post(
        "/delete/1",
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Ali Ahmed" not in response.data
    assert b"No students registered yet." in response.data


def test_duplicate_email(client):
    client.post(
        "/add",
        data={
            "name": "Ali Ahmed",
            "email": "ali@example.com",
            "course": "Software Engineering"
        }
    )

    response = client.post(
        "/add",
        data={
            "name": "Ahmed Khan",
            "email": "ali@example.com",
            "course": "Computer Science"
        }
    )

    assert response.status_code == 400
    assert b"Email already exists." in response.data
