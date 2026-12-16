"""Argparse CLI with subcommands and handler functions."""
import argparse
import sys

from .storage import Storage, StorageError
from .models import User, Project, Task
from .utils import (
    console, parse_date, print_users, print_projects,
    print_tasks, error, success,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pm",
        description="Project Management CLI — manage users, projects and tasks.",
    )
    parser.add_argument("--data", help="Path to JSON data file", default=None)
    sub = parser.add_subparsers(dest="command", required=True)

    # users
    sub.add_parser("list-users", help="List all users")
    p = sub.add_parser("add-user", help="Create a new user")
    p.add_argument("--name", required=True)

    # projects
    p = sub.add_parser("add-project", help="Add a project to a user")
    p.add_argument("--user", required=True)
    p.add_argument("--title", required=True)
    p = sub.add_parser("list-projects", help="List projects for a user")
    p.add_argument("--user", required=True)
    p = sub.add_parser("search-projects", help="Search projects by keyword")
    p.add_argument("--query", required=True)

    # tasks
    p = sub.add_parser("add-task", help="Add a task to a project")
    p.add_argument("--project", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--due", help="Due date (e.g. 2025-01-31)")
    p.add_argument("--assign", help="Username to assign as contributor")
    p = sub.add_parser("list-tasks", help="List tasks for a project")
    p.add_argument("--project", required=True)
    p = sub.add_parser("complete-task", help="Mark a task complete")
    p.add_argument("--project", required=True)
    p.add_argument("--title", required=True)

    return parser


def handle(args, storage: Storage) -> int:
    cmd = args.command

    if cmd == "list-users":
        print_users(storage)
        return 0

    if cmd == "add-user":
        if storage.find_user(args.name):
            error(f"User '{args.name}' already exists.")
            return 1
        storage.users.append(User(title=args.name))
        storage.save()
        success(f"User '{args.name}' created.")
        return 0

    if cmd == "add-project":
        user = storage.find_user(args.user)
        if not user:
            error(f"User '{args.user}' not found.")
            return 1
        if user.find_project(args.title):
            error(f"Project '{args.title}' already exists for {user.title}.")
            return 1
        user.add_project(Project(title=args.title))
        storage.save()
        success(f"Project '{args.title}' added to {user.title}.")
        return 0

    if cmd == "list-projects":
        user = storage.find_user(args.user)
        if not user:
            error(f"User '{args.user}' not found.")
            return 1
        print_projects(user)
        return 0

    if cmd == "search-projects":
        q = args.query.lower()
        matches = [(u, p) for u in storage.users for p in u.projects if q in p.title.lower()]
        if not matches:
            console.print(f"[yellow]No projects matching '{args.query}'.[/yellow]")
            return 0
        for u, p in matches:
            console.print(f"[cyan]{u.title}[/cyan] → [green]{p.title}[/green] ({p.progress():.0f}%)")
        return 0

    if cmd == "add-task":
        user, proj = storage.find_project_anywhere(args.project)
        if not proj:
            error(f"Project '{args.project}' not found.")
            return 1
        if proj.find_task(args.title):
            error(f"Task '{args.title}' already exists in {proj.title}.")
            return 1
        due = None
        if args.due:
            try:
                due = parse_date(args.due)
            except ValueError as exc:
                error(str(exc))
                return 1
        task = Task(title=args.title, due_date=due)
        if args.assign:
            assignee = storage.find_user(args.assign)
            if not assignee:
                error(f"Assignee '{args.assign}' not found.")
                return 1
            task.add_assignee(assignee.id)
        proj.add_task(task)
        storage.save()
        success(f"Task '{args.title}' added to {proj.title}.")
        return 0

    if cmd == "list-tasks":
        _, proj = storage.find_project_anywhere(args.project)
        if not proj:
            error(f"Project '{args.project}' not found.")
            return 1
        print_tasks(proj)
        return 0

    if cmd == "complete-task":
        _, proj = storage.find_project_anywhere(args.project)
        if not proj:
            error(f"Project '{args.project}' not found.")
            return 1
        task = proj.find_task(args.title)
        if not task:
            error(f"Task '{args.title}' not found in {proj.title}.")
            return 1
        task.complete()
        storage.save()
        success(f"Task '{args.title}' marked complete.")
        return 0

    error(f"Unknown command: {cmd}")
    return 1


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        storage = Storage(args.data) if args.data else Storage()
    except StorageError as exc:
        error(str(exc))
        return 2
    return handle(args, storage)


if __name__ == "__main__":
    sys.exit(main())