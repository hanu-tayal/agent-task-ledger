from dataclasses import dataclass, field
from datetime import datetime, UTC
from pathlib import Path
from .git_store import GitStore


@dataclass
class AgentSession:
    """
    Represents a running agent with a persistent identity.
    Inspired by gastown's 'Polecats' — agents with persistent identity but ephemeral sessions.
    """
    name: str
    role: str  # "explorer" | "worker" | "reviewer" | "coordinator"
    task_ids: list[str] = field(default_factory=list)
    registered_at: str = field(default_factory=lambda: datetime.now(UTC).isoformat())
    last_seen: str = field(default_factory=lambda: datetime.now(UTC).isoformat())
    status: str = "active"  # "active" | "idle" | "offline"

    def to_dict(self) -> dict:
        return {
            "name": self.name, "role": self.role, "task_ids": self.task_ids,
            "registered_at": self.registered_at, "last_seen": self.last_seen,
            "status": self.status,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "AgentSession":
        return cls(**d)


class AgentRegistry:
    def __init__(self, store: GitStore):
        self.store = store

    def register(self, name: str, role: str) -> AgentSession:
        agent = AgentSession(name=name, role=role)
        self.store.write_agent(name, agent.to_dict())
        self.store.commit(f"register agent '{name}' [{role}]")
        return agent

    def heartbeat(self, name: str) -> None:
        data = self.store.read_agent(name)
        if data:
            data["last_seen"] = datetime.now(UTC).isoformat()
            data["status"] = "active"
            self.store.write_agent(name, data)

    def list_agents(self) -> list[AgentSession]:
        return [AgentSession.from_dict(d) for d in self.store.list_agents()]

    def get(self, name: str) -> AgentSession | None:
        data = self.store.read_agent(name)
        return AgentSession.from_dict(data) if data else None
