from __future__ import annotations

from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import login_required, current_user
from sqlalchemy import select

from .. import db
from ..models import VirtualView

views_bp = Blueprint("views", __name__, url_prefix="/views")


@views_bp.route("")
@login_required
def list_views():
    views = (
        VirtualView.query.filter_by(owner_id=current_user.id)
        .order_by(VirtualView.name)
        .all()
    )
    return render_template("views/index.html", views=views)


@views_bp.route("/create", methods=["POST"])
@login_required
def create_view():
    name = request.form.get("name", "").strip()
    # For now accept raw JSON-like inputs for minimal prototype
    labels = request.form.get("labels", "").strip()
    spec: dict = {}
    if labels:
        spec["labels"] = [l.strip() for l in labels.split(",") if l.strip()]
    if name:
        exists = VirtualView.query.filter_by(
            owner_id=current_user.id, name=name
        ).first()
        if not exists:
            v = VirtualView(owner_id=current_user.id, name=name, definition=spec)
            db.session.add(v)
            db.session.commit()
    return redirect(url_for("views.list_views"))
