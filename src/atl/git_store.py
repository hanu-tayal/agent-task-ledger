import json
import subprocess
from pathlib import Path
from typing import Optional


class GitStore:
    """
    Stores task/sprint state as JSON files committed to git.
    This gives us persistent state that survives session restarts,
    a full audit trail, and the ability to roll back to any snapshot.

    Inspired by gastown's 'hooks' — git worktrees as persistent storage.
    """

    def __init__(self, base_path: Path):
        self.base_path = base_path
        self.tasks_dir = base_path / ".atl" / "tasks"
        self.sprints_dir = base_path / ".atl" / "sprints"
        self.agents_dir = base_path / ".atl" / "agents"
        self._ensure_dirs()

    def _ensure_dirs(self) -> None:
        self.tasks_dir.mkdir(parents=True, exist_ok=True)
        self.sprints_dir.mkdir(parents=True, exist_ok=True)
        self.agents_dir.mkdir(parents=True, exist_ok=True)

    def write_task(self, task_id: str, data: dict) -> None:
        path = self.tasks_dir / f"{task_id}.json"
        path.write_text(json.dumps(data, indent=2))

    def read_task(self, task_id: str) -> Optional[dict]:
        path = self.tasks_dir / f"{task_id}.json"
        if not path.exists():
            return None
        return json.loads(path.read_text())

    def list_tasks(self) -> list[dict]:
        return [
            json.loads(p.read_text())
            for p in sorted(self.tasks_dir.glob("*.json"))
        ]

    def delete_task(self, task_id: str) -> None:
        path = self.tasks_dir / f"{task_id}.json"
        if path.exists():
            path.unlink()

    def write_sprint(self, sprint_id: str, data: dict) -> None:
        path = self.sprints_dir / f"{sprint_id}.json"
        path.write_text(json.dumps(data, indent=2))

    def read_sprint(self, sprint_id: str) -> Optional[dict]:
        path = self.sprints_dir / f"{sprint_id}.json"
        if not path.exists():
            return None
        return json.loads(path.read_text())

    def list_sprints(self) -> list[dict]:
        return [
            json.loads(p.read_text())
            for p in sorted(self.sprints_dir.glob("*.json"))
        ]

    def write_agent(self, agent_id: str, data: dict) -> None:
        path = self.agents_dir / f"{agent_id}.json"
        path.write_text(json.dumps(data, indent=2))

    def read_agent(self, agent_id: str) -> Optional[dict]:
        path = self.agents_dir / f"{agent_id}.json"
        if not path.exists():
            return None
        return json.loads(path.read_text())

    def list_agents(self) -> list[dict]:
        return [
            json.loads(p.read_text())
            for p in sorted(self.agents_dir.glob("*.json"))
        ]

    def commit(self, message: str) -> None:
        """Commit all .atl/ changes to git for persistent state."""
        try:
            subprocess.run(
                ["git", "add", ".atl/"],
                cwd=self.base_path,
                check=True,
                capture_output=True,
            )
            subprocess.run(
                ["git", "commit", "-m", f"atl: {message}", "--allow-empty"],
                cwd=self.base_path,
                check=True,
                capture_output=True,
            )
        except subprocess.CalledProcessError:
            pass  # Not in a git repo or nothing to commit — fine

    def history(self, limit: int = 20) -> list[str]:
        """Return recent atl commits."""
        try:
            result = subprocess.run(
                ["git", "log", "--oneline", f"-{limit}", "--", ".atl/"],
                cwd=self.base_path,
                capture_output=True,
                text=True,
            )
            return result.stdout.strip().splitlines()
        except subprocess.CalledProcessError:
            return []
