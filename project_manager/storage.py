"""JSON persistence with defensive load/save."""
import json
import os
from pathlib import Path
from typing import Dict, List

from .models import User, Project, Task, _uid

DEFAULT_DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "data.json"


class StorageError(Exception):
    pass


class Storage:
    def __init__(self, path: Path | str = DEFAULT_DATA_FILE):
        self.path = Path(path)
        self.users: List[User] = []
        self.load()

    # ---------- load ----------
    def load(self) -> None:
        if not self.path.exists():
            self.users = []
            return
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as exc:
            raise StorageError(f"Could not read data file {self.path}: {exc}") from exc

        self.users = []
        for u in raw.get("users", []):
            user = User(title=u["title"], id=u.get("id") or _uid())
            user.created_at = u.get("created_at", user.created_at)
            for p in u.get("projects", []):
                proj = Project(title=p["title"], id=p.get("id") or _uid(), user_id=user.id)
                proj.created_at = p.get("created_at", proj.created_at)
                for t in p.get("tasks", []):
                    task = Task(
                        title=t["title"],
                        id=t.get("id") or _uid(),
                        completed=t.get("completed", False),
                        assignees=t.get("assignees", []),
                        due_date=t.get("due_date"),
                    )
                    task.created_at = t.get("created_at", task.created_at)
                    proj.tasks.append(task)
                user.projects.append(proj)
            self.users.append(user)

    # ---------- save ----------
    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "users": [
                {
                    "id": u.id,
                    "title": u.title,
                    "created_at": u.created_at,
                    "projects": [
                        {
                            "id": p.id,
                            "title": p.title,
                            "created_at": p.created_at,
                            "tasks": [
                                {
                                    "id": t.id,
                                    "title": t.title,
                                    "completed": t.completed,
                                    "assignees": t.assignees,
                                    "due_date": t.due_date,
                                    "created_at": t.created_at,
                                }
                                for t in p.tasks
                            ],
                        }
                        for p in u.projects
                    ],
                }
                for u in self.users
            ]
        }
        try:
            self.path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        except OSError as exc:
            raise StorageError(f"Could not write data file {self.path}: {exc}") from exc

    # ---------- lookups ----------
    def find_user(self, name: str):
        return next((u for u in self.users if u.title.lower() == name.lower()), None)

    def find_project_anywhere(self, title: str):
        for u in self.users:
            p = u.find_project(title)
            if p:
                return u, p
        return None, None