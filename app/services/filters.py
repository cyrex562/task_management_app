from __future__ import annotations

from datetime import date
from typing import Any
from sqlalchemy import Select, and_, or_, select

from ..models import Task, TaskList, TaskLabel, Label


def build_task_filter(owner_id: int, spec: dict[str, Any]) -> Select:
    q = select(Task).join(TaskList)
    conds = [TaskList.owner_id == owner_id]
    if labels := spec.get("labels"):
        # tasks having ALL labels (intersection) or ANY? choose ANY for now
        q = q.join(TaskLabel, TaskLabel.task_id == Task.id, isouter=True).join(
            Label, Label.id == TaskLabel.label_id, isouter=True
        )
        conds.append(Label.name.in_(labels))
    if spec.get("completed") is True:
        conds.append(Task.completed.is_(True))
    elif spec.get("completed") is False:
        conds.append(Task.completed.is_(False))
    if due_before := spec.get("due_before"):
        conds.append(Task.due_date <= due_before)
    if due_after := spec.get("due_after"):
        conds.append(Task.due_date >= due_after)
    if pr_min := spec.get("priority_min"):
        conds.append(Task.priority >= pr_min)
    if pr_max := spec.get("priority_max"):
        conds.append(Task.priority <= pr_max)
    if list_ids := spec.get("list_ids"):
        conds.append(Task.list_id.in_(list_ids))
    return q.where(and_(*conds))
