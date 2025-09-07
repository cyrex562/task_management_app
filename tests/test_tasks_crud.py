from datetime import date

from app import create_app, db
from app.models import User, TaskList, Task


def setup_app(tmp_path):
    app = create_app()
    app.config.update(
        TESTING=True,
        SQLALCHEMY_DATABASE_URI=f"sqlite:///{tmp_path/'test.db'}",
        WTF_CSRF_ENABLED=False,
    )
    with app.app_context():
        db.create_all()
    return app


def register_and_login(client, email="u@example.com", password="pw"):
    client.post("/auth/register", data={"email": email, "password": password})
    client.post("/auth/login", data={"email": email, "password": password})


def test_create_and_toggle_task(tmp_path):
    app = setup_app(tmp_path)
    with app.app_context():
        client = app.test_client()
        register_and_login(client)
        # create list
        client.post("/lists/create", data={"name": "Inbox"})
        tl = TaskList.query.first()
        r = client.post(
            "/tasks/create",
            data={"list_id": tl.id, "title": "Test Task", "priority": 3},
        )
        assert r.status_code == 200
        t = Task.query.first()
        assert t.title == "Test Task"
        assert t.priority == 3
        assert not t.completed
        # toggle
        client.post(f"/tasks/{t.id}/toggle")
        assert Task.query.get(t.id).completed is True
