"""Shared utilities: console, date parsing, pretty output."""
from datetime import datetime
from dateutil import parser as date_parser
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

console = Console()


def parse_date(value: str):
    """Parse a human date string; return ISO string or raise ValueError."""
    try:
        return date_parser.parse(value).date().isoformat()
    except (ValueError, OverflowError) as exc:
        raise ValueError(f"Invalid date '{value}': {exc}") from exc


def print_users(storage):
    table = Table(title="Users", show_lines=True, expand=True)
    table.add_column("ID", style="cyan", no_wrap=True, width=10)
    table.add_column("Name", style="green", ratio=3)
    table.add_column("Projects", justify="right", no_wrap=True, width=10)
    for u in storage.users:
        table.add_row(u.id, u.title, str(len(u.projects)))
    console.print(table)


def print_projects(user):
    table = Table(title=f"Projects for {user.title}", show_lines=True, expand=True)
    table.add_column("ID", style="cyan", no_wrap=True, width=10)
    table.add_column("Title", style="green", ratio=3)
    table.add_column("Tasks", justify="right", no_wrap=True, width=8)
    table.add_column("Progress", justify="right", no_wrap=True, width=10)
    for p in user.projects:
        table.add_row(p.id, p.title, str(len(p.tasks)), f"{p.progress():.0f}%")
    console.print(table)


def print_tasks(project):
    table = Table(title=f"Tasks for {project.title}", show_lines=True, expand=True)
    table.add_column("ID", style="cyan", no_wrap=True, width=10)
    table.add_column("Title", style="green", ratio=3)
    table.add_column("Done", justify="center", no_wrap=True, width=6)
    table.add_column("Due", no_wrap=True, width=12)
    table.add_column("Assignees", ratio=2)
    for t in project.tasks:
        table.add_row(
            t.id, t.title,
            "✅" if t.completed else "⬜",
            t.due_date or "-",
            ", ".join(t.assignees) or "-",
        )
    console.print(table)


def error(msg: str):
    console.print(Panel.fit(f"[red]Error:[/red] {msg}", border_style="red"))


def success(msg: str):
    console.print(f"[green]✔[/green] {msg}")