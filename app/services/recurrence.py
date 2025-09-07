from __future__ import annotations

from datetime import date, timedelta
from dateutil.relativedelta import relativedelta
from typing import Iterable, Optional

from ..models import RecurrenceRule, Task
from .. import db

WEEKDAYS = {0: "MO", 1: "TU", 2: "WE", 3: "TH", 4: "FR", 5: "SA", 6: "SU"}


def next_due(task: Task) -> Optional[date]:
    """Compute the next due date for a task with a recurrence rule.

    Simplified initial implementation; later we will expand edge cases.
    """
    if not task.due_date or not task.recurrence_rule:
        return None
    r: RecurrenceRule = task.recurrence_rule
    base = task.due_date
    if r.frequency == "daily":
        return base + timedelta(days=r.interval)
    if r.frequency == "weekly":
        # advance day until matches one of by_weekday
        days = sorted(r.by_weekday or [])
        if not days:
            return base + timedelta(weeks=r.interval)
        # find next weekday after base
        for offset in range(1, 14):  # look ahead two weeks
            candidate = base + timedelta(days=offset)
            if candidate.weekday() in days:
                return candidate
        return base + timedelta(weeks=r.interval)
    if r.frequency == "monthly":
        # Case 1: explicit monthday
        if r.by_monthday:
            nxt = base + relativedelta(months=+r.interval)
            ld = _safe_month_day(nxt.year, nxt.month, r.by_monthday)
            if ld:
                return ld
        # Case 2: nth weekday (by_setpos + by_weekday_single)
        if r.by_setpos and r.by_weekday_single is not None:
            target_month = base + relativedelta(months=+r.interval)
            return _nth_weekday_of_month(
                target_month.year, target_month.month, r.by_weekday_single, r.by_setpos
            )
    if r.frequency == "yearly":
        if r.by_month and r.by_monthday:
            nxt = base + relativedelta(years=+r.interval)
            return nxt.replace(month=r.by_month, day=r.by_monthday)
    return None


def spawn_next_instance_if_needed(task: Task):
    """If task completed and has a recurrence rule, create the next task instance.

    Simplified: duplicates core fields (title, details, priority) and sets due_date to next occurrence.
    """
    if not task.completed or not task.recurrence_rule:
        return
    nd = next_due(task)
    if not nd:
        return
    new_task = Task(
        list_id=task.list_id,
        title=task.title,
        details=task.details,
        priority=task.priority,
        due_date=nd,
    )
    db.session.add(new_task)
    db.session.commit()


def _nth_weekday_of_month(
    year: int, month: int, weekday: int, n: int
) -> Optional[date]:
    """Return the date for the nth weekday of given month/year.

    weekday: 0=Mon..6=Sun, n: 1..5 or -1 for last.
    """
    from calendar import monthrange

    if n == 0:
        return None
    first_weekday, days_in_month = monthrange(year, month)
    # find first occurrence of weekday
    offset = (weekday - first_weekday) % 7
    first_occurrence = date(year, month, 1 + offset)
    if n > 0:
        candidate = first_occurrence + timedelta(weeks=n - 1)
        return candidate if candidate.month == month else None
    else:  # last occurrence
        # start from last day and go backwards
        for d in range(days_in_month, 0, -1):
            cand = date(year, month, d)
            if cand.weekday() == weekday:
                return cand
    return None


def _safe_month_day(year: int, month: int, day: int) -> Optional[date]:
    from calendar import monthrange

    days_in_month = monthrange(year, month)[1]
    if 1 <= day <= days_in_month:
        return date(year, month, day)
    return None
