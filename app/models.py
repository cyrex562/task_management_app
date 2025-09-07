from __future__ import annotations

from datetime import datetime, date
from typing import Optional
from flask_login import UserMixin
from sqlalchemy import (
    Integer,
    String,
    DateTime,
    ForeignKey,
    Text,
    Boolean,
    Date,
    UniqueConstraint,
    Index,
    JSON,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from . import db, login_manager


class User(db.Model, UserMixin):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, index=True
    )
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    lists: Mapped[list[TaskList]] = relationship("TaskList", back_populates="owner")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<User {self.email}>"


@login_manager.user_loader
def load_user(user_id: str) -> Optional[User]:  # pragma: no cover
    return db.session.get(User, int(user_id))


class TaskList(db.Model):
    __tablename__ = "task_lists"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    owner_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    owner: Mapped[User] = relationship("User", back_populates="lists")
    tasks: Mapped[list[Task]] = relationship(
        "Task", back_populates="list", cascade="all, delete-orphan"
    )

    __table_args__ = (UniqueConstraint("owner_id", "name", name="uq_list_owner_name"),)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<TaskList {self.id} {self.name}>"


class Task(db.Model):
    __tablename__ = "tasks"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    list_id: Mapped[int] = mapped_column(
        ForeignKey("task_lists.id"), nullable=False, index=True
    )
    parent_id: Mapped[Optional[int]] = mapped_column(ForeignKey("tasks.id"), index=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    details: Mapped[Optional[str]] = mapped_column(Text)
    priority: Mapped[int] = mapped_column(
        Integer, default=5, nullable=False, index=True
    )
    position: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False
    )  # ordering within list/parent
    due_date: Mapped[Optional[date]] = mapped_column(Date)
    completed: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False, index=True
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    # relationships
    list: Mapped[TaskList] = relationship("TaskList", back_populates="tasks")
    parent: Mapped[Optional["Task"]] = relationship(
        "Task", remote_side=[id], back_populates="children", uselist=False
    )
    children: Mapped[list["Task"]] = relationship(
        "Task", back_populates="parent", cascade="all, delete-orphan"
    )
    labels: Mapped[list[Label]] = relationship(
        "Label", secondary="task_labels", back_populates="tasks"
    )
    recurrence_rule: Mapped[Optional[RecurrenceRule]] = relationship(
        "RecurrenceRule",
        back_populates="task",
        uselist=False,
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Task {self.id} {self.title[:20]}>"


class Label(db.Model):
    __tablename__ = "labels"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    owner_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    color: Mapped[Optional[str]] = mapped_column(String(20))

    tasks: Mapped[list[Task]] = relationship(
        "Task", secondary="task_labels", back_populates="labels"
    )

    __table_args__ = (UniqueConstraint("owner_id", "name", name="uq_label_owner_name"),)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Label {self.name}>"


class TaskLabel(db.Model):
    __tablename__ = "task_labels"
    task_id: Mapped[int] = mapped_column(ForeignKey("tasks.id"), primary_key=True)
    label_id: Mapped[int] = mapped_column(ForeignKey("labels.id"), primary_key=True)

    __table_args__ = (Index("ix_task_label_task_label", "task_id", "label_id"),)


class RecurrenceRule(db.Model):
    __tablename__ = "recurrence_rules"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    task_id: Mapped[int] = mapped_column(
        ForeignKey("tasks.id"), unique=True, nullable=False
    )
    frequency: Mapped[str] = mapped_column(
        String(20), nullable=False
    )  # daily|weekly|monthly|yearly
    interval: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    by_weekday: Mapped[Optional[list[int]]] = mapped_column(
        JSON
    )  # list of ints 0=Mon..6=Sun
    by_monthday: Mapped[Optional[int]] = mapped_column(Integer)
    by_setpos: Mapped[Optional[int]] = mapped_column(Integer)  # 1..5 or -1 for last
    by_weekday_single: Mapped[Optional[int]] = mapped_column(
        Integer
    )  # used with setpos
    by_month: Mapped[Optional[int]] = mapped_column(Integer)  # 1..12 for yearly

    task: Mapped[Task] = relationship("Task", back_populates="recurrence_rule")


class VirtualView(db.Model):
    __tablename__ = "virtual_views"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    owner_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    definition: Mapped[dict] = mapped_column(JSON, nullable=False)  # filter JSON spec
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    __table_args__ = (UniqueConstraint("owner_id", "name", name="uq_view_owner_name"),)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<VirtualView {self.name}>"


# Useful composite indexes
Index("ix_tasks_list_completed", Task.list_id, Task.completed)
Index("ix_tasks_due_priority", Task.due_date, Task.priority)
