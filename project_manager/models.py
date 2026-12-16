"""Domain models: User → Project → Task relationships."""
from __future__ import annotations
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import List, Optional
import uuid


def _uid() -> str:
    return uuid.uuid4().hex[:8]


@dataclass
class Entity:
    """Base dataclass providing identity, timestamps and dict serialization."""
    title: str
    id: str = field(default_factory=_uid)
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> dict:
        return asdict(self)

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} id={self.id} title={self.title!r}>"


@dataclass
class Task(Entity):
    completed: bool = False
    assignees: List[str] = field(default_factory=list)  # many-to-many contributors
    due_date: Optional[str] = None

    def complete(self) -> None:
        self.completed = True

    def add_assignee(self, user_id: str) -> None:
        if user_id not in self.assignees:
            self.assignees.append(user_id)


@dataclass
class Project(Entity):
    user_id: Optional[str] = None
    tasks: List[Task] = field(default_factory=list)

    def add_task(self, task: Task) -> Task:
        self.tasks.append(task)
        return task

    def find_task(self, title: str) -> Optional[Task]:
        return next((t for t in self.tasks if t.title.lower() == title.lower()), None)

    def progress(self) -> float:
        if not self.tasks:
            return 0.0
        return 100 * sum(t.completed for t in self.tasks) / len(self.tasks)


@dataclass
class User(Entity):
    projects: List[Project] = field(default_factory=list)

    def add_project(self, project: Project) -> Project:
        project.user_id = self.id
        self.projects.append(project)
        return project

    def find_project(self, title: str) -> Optional[Project]:
        return next((p for p in self.projects if p.title.lower() == title.lower()), None)