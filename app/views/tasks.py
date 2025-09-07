from __future__ import annotations

from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from sqlalchemy import select

from .. import db
from ..models import Task, TaskList, Label
from ..services.recurrence import spawn_next_instance_if_needed

tasks_bp = Blueprint("tasks", __name__, url_prefix="/tasks")


def _user_lists_query():
    return TaskList.query.filter_by(owner_id=current_user.id)


@tasks_bp.route("/create", methods=["POST"])  # expects list_id, title
@login_required
def create_task():
    list_id = int(request.form.get("list_id", 0))
    title = request.form.get("title", "").strip()
    priority = int(request.form.get("priority", 5) or 5)
    due_raw = request.form.get("due_date")
    task_list = TaskList.query.filter_by(
        id=list_id, owner_id=current_user.id
    ).first_or_404()
    if not title:
        flash("Title required", "error")
    else:
        t = Task(list_id=task_list.id, title=title, priority=priority)
        if due_raw:
            try:
                t.due_date = date.fromisoformat(due_raw)
            except ValueError:
                pass
        db.session.add(t)
        db.session.commit()
    return _render_tasks_fragment(task_list.id)


@tasks_bp.route("/<int:task_id>/toggle", methods=["POST"])
@login_required
def toggle_task(task_id: int):
    task = (
        Task.query.join(TaskList)
        .filter(Task.id == task_id, TaskList.owner_id == current_user.id)
        .first_or_404()
    )
    task.completed = not task.completed
    if task.completed:
        from datetime import datetime

        task.completed_at = datetime.utcnow()
    else:
        task.completed_at = None
    db.session.commit()
    # attempt recurrence spawn
    spawn_next_instance_if_needed(task)
    return _render_tasks_fragment(task.list_id)


@tasks_bp.route("/<int:task_id>/edit", methods=["POST"])
@login_required
def edit_task(task_id: int):
    task = (
        Task.query.join(TaskList)
        .filter(Task.id == task_id, TaskList.owner_id == current_user.id)
        .first_or_404()
    )
    title = request.form.get("title")
    priority = request.form.get("priority")
    due_raw = request.form.get("due_date")
    if title:
        task.title = title.strip()
    if priority and priority.isdigit():
        task.priority = int(priority)
    if due_raw is not None:
        if due_raw == "":
            task.due_date = None
        else:
            try:
                task.due_date = date.fromisoformat(due_raw)
            except ValueError:
                pass
    db.session.commit()
    return _render_tasks_fragment(task.list_id)


@tasks_bp.route("/<int:task_id>/move", methods=["POST"])
@login_required
def move_task(task_id: int):
    new_list_id = int(request.form.get("list_id", 0))
    task = (
        Task.query.join(TaskList)
        .filter(Task.id == task_id, TaskList.owner_id == current_user.id)
        .first_or_404()
    )
    target_list = TaskList.query.filter_by(
        id=new_list_id, owner_id=current_user.id
    ).first_or_404()
    task.list_id = target_list.id
    db.session.commit()
    return _render_tasks_fragment(target_list.id)


@tasks_bp.route("/<int:task_id>/delete", methods=["POST"])
@login_required
def delete_task(task_id: int):
    task = (
        Task.query.join(TaskList)
        .filter(Task.id == task_id, TaskList.owner_id == current_user.id)
        .first_or_404()
    )
    list_id = task.list_id
    db.session.delete(task)
    db.session.commit()
    return _render_tasks_fragment(list_id)


@tasks_bp.route("/fragment/<int:list_id>")
@login_required
def tasks_fragment(list_id: int):
    task_list = TaskList.query.filter_by(
        id=list_id, owner_id=current_user.id
    ).first_or_404()
    return _render_tasks_fragment(task_list.id)


def _render_tasks_fragment(list_id: int):
    tasks = (
        Task.query.filter_by(list_id=list_id)
        .order_by(Task.priority, Task.due_date.is_(None), Task.due_date, Task.position)
        .all()
    )
    lists = (
        TaskList.query.filter_by(owner_id=current_user.id).order_by(TaskList.name).all()
    )
    return render_template(
        "partials/task_rows.html", tasks=tasks, lists=lists, current_list_id=list_id
    )
