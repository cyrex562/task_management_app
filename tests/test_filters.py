from datetime import date

from app import create_app, db
from app.models import User, TaskList, Task, Label
from app.services.filters import build_task_filter


def setup(tmp_path):
    app = create_app()
    app.config.update(
        TESTING=True,
        SQLALCHEMY_DATABASE_URI=f"sqlite:///{tmp_path/'f.db'}",
        WTF_CSRF_ENABLED=False,
    )
    with app.app_context():
        db.create_all()
    return app


def test_filter_by_label(tmp_path):
    app = setup(tmp_path)
    with app.app_context():
        from werkzeug.security import generate_password_hash

        u = User(email="a@b.c", password_hash=generate_password_hash("pw"))
        db.session.add(u)
        db.session.commit()
        tl = TaskList(owner_id=u.id, name="Inbox")
        db.session.add(tl)
        lab = Label(owner_id=u.id, name="work")
        db.session.add(lab)
        db.session.commit()
        t = Task(list_id=tl.id, title="Task 1")
        t.labels.append(lab)
        db.session.add(t)
        db.session.commit()
        spec = {"labels": ["work"]}
        q = build_task_filter(u.id, spec)
        res = db.session.execute(q).scalars().all()
        assert len(res) == 1
        assert res[0].title == "Task 1"
