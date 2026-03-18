from dataclasses import dataclass, field
from datetime import datetime, UTC
from typing import Optional
import uuid


@dataclass
class Sprint:
    name: str
    task_ids: list[str] = field(default_factory=list)
    agent_assignments: dict[str, list[str]] = field(default_factory=dict)  # agent -> [task_id]
    status: str = "active"  # "active" | "completed" | "archived"
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    created_at: str = field(default_factory=lambda: datetime.now(UTC).isoformat())
    goal: str = ""

    def assign(self, agent: str, task_id: str) -> None:
        if agent not in self.agent_assignments:
            self.agent_assignments[agent] = []
        if task_id not in self.agent_assignments[agent]:
            self.agent_assignments[agent].append(task_id)
        if task_id not in self.task_ids:
            self.task_ids.append(task_id)

    def to_dict(self) -> dict:
        return {
            "id": self.id, "name": self.name, "task_ids": self.task_ids,
            "agent_assignments": self.agent_assignments, "status": self.status,
            "created_at": self.created_at, "goal": self.goal,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Sprint":
        return cls(**d)
