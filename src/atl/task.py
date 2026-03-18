from dataclasses import dataclass, field
from datetime import datetime, UTC
from typing import Optional
import uuid

TaskStatus = str  # "todo" | "in_progress" | "review" | "done" | "blocked"


@dataclass
class Task:
    title: str
    description: str = ""
    status: TaskStatus = "todo"
    agent: Optional[str] = None          # which agent owns this task
    tags: list[str] = field(default_factory=list)
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    created_at: str = field(default_factory=lambda: datetime.now(UTC).isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now(UTC).isoformat())
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "id": self.id, "title": self.title, "description": self.description,
            "status": self.status, "agent": self.agent, "tags": self.tags,
            "created_at": self.created_at, "updated_at": self.updated_at,
            "notes": self.notes,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Task":
        return cls(**d)
