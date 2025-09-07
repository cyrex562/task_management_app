from __future__ import annotations

from flask import Blueprint, render_template, request, flash
from flask_login import login_required, current_user

from .. import db
from ..models import Label, Task, TaskList

labels_bp = Blueprint("labels", __name__, url_prefix="/labels")


@labels_bp.route("", methods=["GET"])  # list labels
@login_required
def list_labels():
    labels = Label.query.filter_by(owner_id=current_user.id).order_by(Label.name).all()
    return render_template("partials/labels.html", labels=labels)


@labels_bp.route("/create", methods=["POST"])
@login_required
def create_label():
    name = request.form.get("name", "").strip()
    color = request.form.get("color") or None
    if name:
        exists = Label.query.filter_by(owner_id=current_user.id, name=name).first()
        if not exists:
            l = Label(owner_id=current_user.id, name=name, color=color)
            db.session.add(l)
            db.session.commit()
        else:
            flash("Label exists", "error")
    labels = Label.query.filter_by(owner_id=current_user.id).order_by(Label.name).all()
    return render_template("partials/labels.html", labels=labels)


@labels_bp.route("/<int:label_id>/delete", methods=["POST"])
@login_required
def delete_label(label_id: int):
    l = Label.query.filter_by(id=label_id, owner_id=current_user.id).first_or_404()
    db.session.delete(l)
    db.session.commit()
    labels = Label.query.filter_by(owner_id=current_user.id).order_by(Label.name).all()
    return render_template("partials/labels.html", labels=labels)


@labels_bp.route("/assign", methods=["POST"])
@login_required
def assign_label():
    task_id = int(request.form.get("task_id", 0))
    label_id = int(request.form.get("label_id", 0))
    task = (
        Task.query.join(TaskList)
        .filter(Task.id == task_id, TaskList.owner_id == current_user.id)
        .first_or_404()
    )
    label = Label.query.filter_by(id=label_id, owner_id=current_user.id).first_or_404()
    if label not in task.labels:
        task.labels.append(label)
        db.session.commit()
    return "OK"


@labels_bp.route("/remove", methods=["POST"])
@login_required
def remove_label():
    task_id = int(request.form.get("task_id", 0))
    label_id = int(request.form.get("label_id", 0))
    task = (
        Task.query.join(TaskList)
        .filter(Task.id == task_id, TaskList.owner_id == current_user.id)
        .first_or_404()
    )
    task.labels = [l for l in task.labels if l.id != label_id]
    db.session.commit()
    return "OK"
