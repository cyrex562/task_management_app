from __future__ import annotations

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from .. import db
from ..models import TaskList, Task

lists_bp = Blueprint("lists", __name__, url_prefix="/lists")


@lists_bp.route("", methods=["GET"])  # /lists
@login_required
def list_lists():
    lists = (
        TaskList.query.filter_by(owner_id=current_user.id).order_by(TaskList.name).all()
    )
    if request.headers.get("HX-Request"):
        return render_template("partials/list_list.html", lists=lists)
    return render_template("lists/index.html", lists=lists)


@lists_bp.route("/<int:list_id>")
@login_required
def list_detail(list_id: int):
    l = TaskList.query.filter_by(id=list_id, owner_id=current_user.id).first_or_404()
    tasks = (
        Task.query.filter_by(list_id=l.id)
        .order_by(Task.priority, Task.due_date.is_(None), Task.due_date)
        .all()
    )
    return render_template("lists/detail.html", list=l, tasks=tasks)


@lists_bp.route("/board")
@login_required
def board():
    lists = (
        TaskList.query.filter_by(owner_id=current_user.id).order_by(TaskList.name).all()
    )
    # eager load tasks (simplistic)
    tasks_by_list = {l.id: [] for l in lists}
    for t in (
        Task.query.join(TaskList).filter(TaskList.owner_id == current_user.id).all()
    ):
        tasks_by_list[t.list_id].append(t)
    return render_template("board.html", lists=lists, tasks_by_list=tasks_by_list)


@lists_bp.route("/create", methods=["POST"])
@login_required
def create_list():
    name = request.form.get("name", "").strip()
    if not name:
        flash("Name required", "error")
    else:
        exists = TaskList.query.filter_by(owner_id=current_user.id, name=name).first()
        if exists:
            flash("List name exists", "error")
        else:
            l = TaskList(owner_id=current_user.id, name=name)
            db.session.add(l)
            db.session.commit()
    lists = (
        TaskList.query.filter_by(owner_id=current_user.id).order_by(TaskList.name).all()
    )
    return render_template("partials/list_list.html", lists=lists)


@lists_bp.route("/<int:list_id>/rename", methods=["POST"])
@login_required
def rename_list(list_id: int):
    l = TaskList.query.filter_by(id=list_id, owner_id=current_user.id).first_or_404()
    name = request.form.get("name", "").strip()
    if name:
        l.name = name
        db.session.commit()
    lists = (
        TaskList.query.filter_by(owner_id=current_user.id).order_by(TaskList.name).all()
    )
    return render_template("partials/list_list.html", lists=lists)


@lists_bp.route("/<int:list_id>/delete", methods=["POST"])
@login_required
def delete_list(list_id: int):
    l = TaskList.query.filter_by(id=list_id, owner_id=current_user.id).first_or_404()
    db.session.delete(l)
    db.session.commit()
    lists = (
        TaskList.query.filter_by(owner_id=current_user.id).order_by(TaskList.name).all()
    )
    return render_template("partials/list_list.html", lists=lists)
