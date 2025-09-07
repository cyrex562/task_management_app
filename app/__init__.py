from __future__ import annotations

import os
from flask import Flask
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from dotenv import load_dotenv

# global extensions

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()


def create_app() -> Flask:
    load_dotenv()
    app = Flask(__name__)

    app.config.setdefault("SECRET_KEY", os.getenv("SECRET_KEY", "dev"))
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
        "DATABASE_URL", "sqlite:///dev.db"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    # CORS for React dev server (default localhost:5173)
    CORS(
        app,
        resources={
            r"/api/*": {"origins": ["http://localhost:5173", "http://127.0.0.1:5173"]}
        },
        supports_credentials=True,
    )

    from . import models  # noqa: F401
    from .views.main import main_bp
    from .views.auth import auth_bp
    from .views.lists import lists_bp
    from .views.tasks import tasks_bp
    from .views.labels import labels_bp
    from .views.views import views_bp
    from .views.api import api_bp
    from .views.views import views_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(lists_bp)
    app.register_blueprint(tasks_bp)
    app.register_blueprint(labels_bp)
    app.register_blueprint(views_bp)
    app.register_blueprint(api_bp, url_prefix="/api")

    @app.route("/healthz")
    def healthz():
        return {"status": "ok"}

    # Optional React build serving (production). If frontend/dist exists, serve index for /app and /app/*
    build_dir = os.path.join(os.path.dirname(__file__), "..", "frontend", "dist")
    build_dir = os.path.abspath(build_dir)
    if os.path.isdir(build_dir):
        from flask import send_from_directory

        @app.route("/app")
        @app.route("/app/<path:path>")
        def serve_react(path: str | None = None):  # pragma: no cover (optional path)
            if path and os.path.exists(os.path.join(build_dir, path)):
                return send_from_directory(build_dir, path)
            return send_from_directory(build_dir, "index.html")

    return app
