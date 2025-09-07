from __future__ import annotations

from flask import Blueprint, jsonify, request, abort
from flask_login import login_required, current_user
from datetime import date

from .. import db
from ..models import TaskList, Task, Label, RecurrenceRule

api_bp = Blueprint("api", __name__)


def _owns_list(list_id: int) -> TaskList:
    return TaskList.query.filter_by(id=list_id, owner_id=current_user.id).first_or_404()


def _task_for_user(task_id: int) -> Task:
    return (
        Task.query.join(TaskList)
        .filter(Task.id == task_id, TaskList.owner_id == current_user.id)
        .first_or_404()
    )


@api_bp.get("/lists")
@login_required
def api_lists():
    lists = (
        TaskList.query.filter_by(owner_id=current_user.id).order_by(TaskList.name).all()
    )
    return jsonify(
        [
            {"id": l.id, "name": l.name, "description": l.description or ""}
            for l in lists
        ]
    )


@api_bp.post("/lists")
@login_required
def api_create_list():
    data = request.get_json() or {}
    name = (data.get("name") or "").strip()
    if not name:
        abort(400, "name required")
    l = TaskList(
        owner_id=current_user.id, name=name, description=data.get("description")
    )
    db.session.add(l)
    db.session.commit()
    return jsonify({"id": l.id, "name": l.name}), 201


@api_bp.get("/lists/<int:list_id>/tasks")
@login_required
def api_list_tasks(list_id: int):
    _owns_list(list_id)
    tasks = (
        Task.query.filter_by(list_id=list_id)
        .order_by(Task.priority, Task.due_date.is_(None), Task.due_date, Task.position)
        .all()
    )
    return jsonify([_task_json(t) for t in tasks])


@api_bp.post("/lists/<int:list_id>/reorder")
@login_required
def api_reorder_tasks(list_id: int):
    _owns_list(list_id)
    data = request.get_json() or {}
    order = data.get("order")
    if not isinstance(order, list):
        abort(400, "order list required")
    id_to_task = {
        t.id: t
        for t in Task.query.filter(Task.list_id == list_id, Task.id.in_(order)).all()
    }
    for idx, task_id in enumerate(order):
        t = id_to_task.get(task_id)
        if t:
            t.position = idx
    db.session.commit()
    return jsonify({"status": "ok"})


@api_bp.post("/tasks")
@login_required
def api_create_task():
    data = request.get_json() or {}
    list_id = data.get("list_id")
    title = (data.get("title") or "").strip()
    if not list_id or not title:
        abort(400, "list_id and title required")
    _owns_list(list_id)
    t = Task(list_id=list_id, title=title, priority=int(data.get("priority") or 5))
    if due := data.get("due_date"):
        try:
            t.due_date = date.fromisoformat(due)
        except ValueError:
            pass
    db.session.add(t)
    db.session.commit()
    return jsonify(_task_json(t)), 201


@api_bp.get("/tasks/<int:task_id>")
@login_required
def api_get_task(task_id: int):
    t = _task_for_user(task_id)
    return jsonify(_task_json(t))


@api_bp.patch("/tasks/<int:task_id>")
@login_required
def api_update_task(task_id: int):
    t = _task_for_user(task_id)
    data = request.get_json() or {}
    if "title" in data:
        t.title = (data["title"] or "").strip() or t.title
    if "priority" in data:
        try:
            t.priority = int(data["priority"])
        except (ValueError, TypeError):
            pass
    if "due_date" in data:
        val = data["due_date"]
        if not val:
            t.due_date = None
        else:
            try:
                t.due_date = date.fromisoformat(val)
            except ValueError:
                pass
    if "completed" in data:
        t.completed = bool(data["completed"])
    if "list_id" in data:
        new_list = _owns_list(int(data["list_id"]))
        t.list_id = new_list.id
    db.session.commit()
    return jsonify(_task_json(t))


@api_bp.delete("/tasks/<int:task_id>")
@login_required
def api_delete_task(task_id: int):
    t = _task_for_user(task_id)
    db.session.delete(t)
    db.session.commit()
    return "", 204


@api_bp.get("/labels")
@login_required
def api_labels():
    labels = Label.query.filter_by(owner_id=current_user.id).order_by(Label.name).all()
    return jsonify([{"id": l.id, "name": l.name, "color": l.color} for l in labels])


@api_bp.post("/labels")
@login_required
def api_create_label():
    data = request.get_json() or {}
    name = (data.get("name") or "").strip()
    color = data.get("color") or None
    if not name:
        abort(400, "name required")
    exists = Label.query.filter_by(owner_id=current_user.id, name=name).first()
    if exists:
        abort(409, "label exists")
    l = Label(owner_id=current_user.id, name=name, color=color)
    db.session.add(l)
    db.session.commit()
    return jsonify({"id": l.id, "name": l.name, "color": l.color}), 201


@api_bp.post("/tasks/<int:task_id>/labels")
@login_required
def api_assign_label(task_id: int):
    t = _task_for_user(task_id)
    data = request.get_json() or {}
    label_id = data.get("label_id")
    label = Label.query.filter_by(id=label_id, owner_id=current_user.id).first_or_404()
    if label not in t.labels:
        t.labels.append(label)
        db.session.commit()
    return jsonify(_task_json(t))


@api_bp.delete("/tasks/<int:task_id>/labels/<int:label_id>")
@login_required
def api_remove_label(task_id: int, label_id: int):
    t = _task_for_user(task_id)
    t.labels = [lb for lb in t.labels if lb.id != label_id]
    db.session.commit()
    return jsonify(_task_json(t))


@api_bp.get("/tasks/<int:task_id>/recurrence")
@login_required
def api_get_recurrence(task_id: int):
    t = _task_for_user(task_id)
    if not t.recurrence_rule:
        return jsonify(None)
    return jsonify(_rr_json(t.recurrence_rule))


@api_bp.put("/tasks/<int:task_id>/recurrence")
@login_required
def api_put_recurrence(task_id: int):
    t = _task_for_user(task_id)
    data = request.get_json() or {}
    # Expect frequency & interval; optional pattern fields
    freq = data.get("frequency")
    interval = int(data.get("interval") or 1)
    if freq not in {"daily", "weekly", "monthly", "yearly"}:
        abort(400, "invalid frequency")
    if not t.recurrence_rule:
        rr = RecurrenceRule(task_id=t.id, frequency=freq, interval=interval)
        db.session.add(rr)
        t.recurrence_rule = rr
    else:
        rr = t.recurrence_rule
        rr.frequency = freq
        rr.interval = interval
    # assign optional fields
    rr.by_weekday = data.get("by_weekday") or None
    rr.by_monthday = data.get("by_monthday") or None
    rr.by_setpos = data.get("by_setpos") or None
    rr.by_weekday_single = data.get("by_weekday_single") or None
    rr.by_month = data.get("by_month") or None
    db.session.commit()
    return jsonify(_rr_json(rr))


@api_bp.delete("/tasks/<int:task_id>/recurrence")
@login_required
def api_delete_recurrence(task_id: int):
    t = _task_for_user(task_id)
    if t.recurrence_rule:
        db.session.delete(t.recurrence_rule)
        db.session.commit()
    return "", 204


def _task_json(t: Task) -> dict:
    return {
        "id": t.id,
        "list_id": t.list_id,
        "title": t.title,
        "priority": t.priority,
        "due_date": t.due_date.isoformat() if t.due_date else None,
        "completed": t.completed,
        "position": t.position,
        "labels": [lb.name for lb in t.labels],
    }


def _rr_json(r: RecurrenceRule) -> dict:
    return {
        "frequency": r.frequency,
        "interval": r.interval,
        "by_weekday": r.by_weekday,
        "by_monthday": r.by_monthday,
        "by_setpos": r.by_setpos,
        "by_weekday_single": r.by_weekday_single,
        "by_month": r.by_month,
    }
