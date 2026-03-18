from pathlib import Path
from datetime import datetime, UTC
from .git_store import GitStore
from .task import Task
from .sprint import Sprint


class Ledger:
    """
    The central state manager for agent tasks and sprints.
    All state is persisted via GitStore — survives session restarts.
    """

    def __init__(self, path: Path | None = None):
        self.store = GitStore(path or Path.cwd())

    # ── Tasks ─────────────────────────────────────────────────────────────

    def add_task(self, title: str, description: str = "", tags: list[str] | None = None) -> Task:
        task = Task(title=title, description=description, tags=tags or [])
        self.store.write_task(task.id, task.to_dict())
        self.store.commit(f"add task '{title}' [{task.id}]")
        return task

    def get_task(self, task_id: str) -> Task | None:
        data = self.store.read_task(task_id)
        return Task.from_dict(data) if data else None

    def update_task(self, task_id: str, **kwargs) -> Task | None:
        task = self.get_task(task_id)
        if not task:
            return None
        for key, value in kwargs.items():
            setattr(task, key, value)
        task.updated_at = datetime.now(UTC).isoformat()
        self.store.write_task(task.id, task.to_dict())
        self.store.commit(f"update task [{task_id}] {list(kwargs.keys())}")
        return task

    def claim_task(self, task_id: str, agent: str) -> Task | None:
        return self.update_task(task_id, agent=agent, status="in_progress")

    def complete_task(self, task_id: str, note: str = "") -> Task | None:
        task = self.get_task(task_id)
        if not task:
            return None
        task.status = "done"
        task.updated_at = datetime.now(UTC).isoformat()
        if note:
            task.notes.append(f"{datetime.now(UTC).isoformat()}: {note}")
        self.store.write_task(task.id, task.to_dict())
        self.store.commit(f"complete task [{task_id}]")
        return task

    def list_tasks(self, status: str | None = None, agent: str | None = None) -> list[Task]:
        tasks = [Task.from_dict(d) for d in self.store.list_tasks()]
        if status:
            tasks = [t for t in tasks if t.status == status]
        if agent:
            tasks = [t for t in tasks if t.agent == agent]
        return tasks

    # ── Sprints ───────────────────────────────────────────────────────────

    def create_sprint(self, name: str, goal: str = "") -> Sprint:
        sprint = Sprint(name=name, goal=goal)
        self.store.write_sprint(sprint.id, sprint.to_dict())
        self.store.commit(f"create sprint '{name}' [{sprint.id}]")
        return sprint

    def get_sprint(self, sprint_id: str) -> Sprint | None:
        data = self.store.read_sprint(sprint_id)
        return Sprint.from_dict(data) if data else None

    def assign_to_sprint(self, sprint_id: str, task_id: str, agent: str) -> Sprint | None:
        sprint = self.get_sprint(sprint_id)
        if not sprint:
            return None
        sprint.assign(agent, task_id)
        self.store.write_sprint(sprint.id, sprint.to_dict())
        self.store.commit(f"assign task [{task_id}] to agent '{agent}' in sprint [{sprint_id}]")
        return sprint

    def list_sprints(self, status: str | None = None) -> list[Sprint]:
        sprints = [Sprint.from_dict(d) for d in self.store.list_sprints()]
        if status:
            sprints = [s for s in sprints if s.status == status]
        return sprints

    # ── History ───────────────────────────────────────────────────────────

    def history(self, limit: int = 20) -> list[str]:
        return self.store.history(limit)
