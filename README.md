# Django Task Manager (TaskFlow)

A multi-user task management web application built with **Django** featuring user registration, login, and strict per-user task privacy.

## Features

- **User Registration & Authentication**: Secure sign-up, login, and logout using Django's authentication system.
- **Per-User Task Isolation**: Every query and view is scoped to `request.user` so users can only view, edit, toggle, or delete their own tasks.
- **Full Task CRUD**: Add tasks with priority (`Low`, `Medium`, `High`) and optional due date, edit existing tasks, delete with confirmation, and toggle tasks between **Pending** and **Done** in one click.
- **Dashboard Summary & Filters**: Live counters for total, pending, and completed tasks, plus search and status/priority filters.
- **Django Admin Integration**: Manage users and tasks via `/admin/`.

## Tech Stack

- **Backend**: Python 3.12, Django
- **Frontend**: Django Templates, Bootstrap 5, Custom CSS
- **Database**: SQLite (default for local development)

## Quick Start

```bash
git clone https://github.com/vijaykryadav2/django-task-manager.git
cd django-task-manager
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Visit `http://127.0.0.1:8000/`, sign up for an account, and start managing your tasks.

## Running Tests

```bash
python manage.py test
```

## Author

**Vijay Kumar Yadav** — Python & Django Developer  
GitHub: [https://github.com/vijaykryadav2](https://github.com/vijaykryadav2)
