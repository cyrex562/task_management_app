# Task Management App

A Flask + SQLAlchemy 2 task management application supporting hierarchical tasks, dynamic virtual views, recurrence rules, labels, priorities, and multiple presentation modes (table + kanban) using htmx for progressive enhancement.

## Tech Stack

- Backend: Flask 3, SQLAlchemy 2 (async-ready patterns optional), Flask-Migrate
- DB: SQLite (dev) / PostgreSQL (prod)
- Auth: Username/password (Flask-Login) + optional OIDC (Authlib)
- Storage: Local filesystem + optional S3 for attachments (future)
- Frontend: htmx + Tailwind (planned) + minimal JS

## Core Concepts

- TaskList: Container of tasks
- Task: May have parent -> sub-task tree
- Label: Many-to-many with Task
- VirtualView: Saved dynamic filter definition (labels, due range, priority range, completion state, list ids)
- RecurrenceRule: Defines pattern that spawns new Task instances upon completion or when due (RRULE-like subset)

## Initial Milestones

1. Project scaffolding (this commit)
2. Models + migrations
3. Basic auth & session management
4. CRUD for lists & tasks (table view) with htmx partials
5. Labels + filtering + virtual views
6. Recurrence engine (daily/weekly/monthly + specific weekdays + nth weekday-of-month)
7. Kanban board mode (drag + drop list changes)
8. OIDC integration option
9. S3 storage option for attachments

## Running (Dev)

```bash
python -m venv .venv
source .venv/Scripts/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env  # then edit
flask --app app run --debug
```

### Database Migrations

Using Flask-Migrate / Alembic.

Common commands:

```bash
flask --app app db init        # (already done in repo once)
flask --app app db migrate -m "message"
flask --app app db upgrade
flask --app app db downgrade -1
flask --app app db stamp head  # mark existing schema without generating
```

To reset local dev DB (SQLite):

```
Remove-Item dev.db; flask --app app db upgrade
```

## Tests

```
pytest
```

## Recurrence Rules Draft

Patterns supported (phase 1):

- every N days
- every week on (Mon,Wed,Fri)
- every month on day X
- every month on the 1st/2nd/3rd/4th/last <weekday>
- every year on Month/Day

Internal storage fields (subject to change):

- frequency: daily|weekly|monthly|yearly
- interval: int (default 1)
- by_weekday: JSON array of ints (0=Mon..6=Sun)
- by_monthday: int
- by_setpos: int (e.g. 3 for 3rd)
- by_weekday_single: int (weekday used with by_setpos)
- by_month: int (1-12)

## License

MIT (placeholder)
