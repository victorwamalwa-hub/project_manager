import json
import pytest
from project_manager.cli import main
from project_manager.models import User, Project, Task
from project_manager.storage import Storage, StorageError
from project_manager.utils import parse_date


def test_user_add_project_sets_owner():
    u = User(title="Alex")
    p = Project(title="CLI Tool")
    u.add_project(p)
    assert p.user_id == u.id
    assert p in u.projects


def test_project_task_progress():
    p = Project(title="P")
    p.add_task(Task(title="t1"))
    t2 = Task(title="t2")
    t2.complete()
    p.add_task(t2)
    assert p.progress() == 50.0


def test_task_add_assignee_idempotent():
    t = Task(title="t")
    t.add_assignee("u1")
    t.add_assignee("u1")
    assert t.assignees == ["u1"]


def test_entity_dataclass_fields_and_serialization():
    u = User(title="Alex")
    assert u.id
    assert u.created_at
    assert u.to_dict()["title"] == "Alex"


def test_storage_roundtrip(tmp_path):
    path = tmp_path / "data.json"
    s = Storage(path)
    u = User(title="Alex")
    p = Project(title="CLI Tool")
    p.add_task(Task(title="Implement add-task", due_date="2025-01-31"))
    u.add_project(p)
    s.users.append(u)
    s.save()

    s2 = Storage(path)
    assert len(s2.users) == 1
    assert s2.users[0].title == "Alex"
    assert s2.users[0].projects[0].tasks[0].title == "Implement add-task"


def test_storage_generates_ids_when_missing(tmp_path):
    path = tmp_path / "data.json"
    path.write_text(json.dumps({
        "users": [{
            "title": "Alex",
            "projects": [{
                "title": "CLI Tool",
                "tasks": [{"title": "Implement"}],
            }],
        }],
    }))

    user = Storage(path).users[0]
    project = user.projects[0]
    task = project.tasks[0]

    assert user.id
    assert project.id
    assert task.id
    assert project.user_id == user.id


def test_storage_corrupt_file(tmp_path):
    path = tmp_path / "data.json"
    path.write_text("{not json")
    with pytest.raises(StorageError):
        Storage(path)


def test_parse_date_valid():
    assert parse_date("2025-01-31") == "2025-01-31"


def test_parse_date_invalid():
    with pytest.raises(ValueError):
        parse_date("not-a-date")


def test_cli_end_to_end(tmp_path):
    data = tmp_path / "cli.json"
    assert main(["--data", str(data), "add-user", "--name", "Alex"]) == 0
    assert main(["--data", str(data), "add-project", "--user", "Alex", "--title", "CLI Tool"]) == 0
    assert main(["--data", str(data), "add-task", "--project", "CLI Tool", "--title", "T1"]) == 0
    assert main(["--data", str(data), "complete-task", "--project", "CLI Tool", "--title", "T1"]) == 0
    # error path: unknown user returns non-zero
    assert main(["--data", str(data), "add-project", "--user", "Ghost", "--title", "X"]) == 1