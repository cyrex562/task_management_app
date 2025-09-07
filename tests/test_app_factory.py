from app import create_app, db


def test_app_factory(tmp_path):
    app = create_app()
    app.config.update(
        SQLALCHEMY_DATABASE_URI=f"sqlite:///{tmp_path/'test.db'}", TESTING=True
    )
    with app.app_context():
        db.create_all()
        client = app.test_client()
        resp = client.get("/healthz")
        assert resp.status_code == 200
        assert resp.json["status"] == "ok"
