import pytest
import tempfile
from pathlib import Path
from atl.ledger import Ledger


@pytest.fixture
def ledger(tmp_path):
    return Ledger(tmp_path)


def test_add_and_get_task(ledger):
    t = ledger.add_task("Build API", "REST endpoints", tags=["api"])
    fetched = ledger.get_task(t.id)
    assert fetched is not None
    assert fetched.title == "Build API"
    assert fetched.tags == ["api"]


def test_claim_and_complete(ledger):
    t = ledger.add_task("Write tests")
    claimed = ledger.claim_task(t.id, "agent-1")
    assert claimed.agent == "agent-1"
    assert claimed.status == "in_progress"
    done = ledger.complete_task(t.id, "All tests passing")
    assert done.status == "done"
    assert "All tests passing" in done.notes[0]


def test_list_with_filter(ledger):
    t1 = ledger.add_task("Task A")
    t2 = ledger.add_task("Task B")
    ledger.claim_task(t1.id, "agent-x")
    in_progress = ledger.list_tasks(status="in_progress")
    assert len(in_progress) == 1
    assert in_progress[0].id == t1.id


def test_sprint_workflow(ledger):
    t1 = ledger.add_task("Feature X")
    t2 = ledger.add_task("Feature Y")
    s = ledger.create_sprint("Sprint 1", goal="Ship MVP")
    ledger.assign_to_sprint(s.id, t1.id, "agent-a")
    ledger.assign_to_sprint(s.id, t2.id, "agent-b")
    s_loaded = ledger.get_sprint(s.id)
    assert t1.id in s_loaded.task_ids
    assert s_loaded.agent_assignments["agent-a"] == [t1.id]


def test_get_nonexistent_task(ledger):
    result = ledger.get_task("deadbeef")
    assert result is None


def test_update_task(ledger):
    t = ledger.add_task("Optimize query")
    updated = ledger.update_task(t.id, status="review", agent="reviewer-1")
    assert updated.status == "review"
    assert updated.agent == "reviewer-1"


def test_list_tasks_by_agent(ledger):
    t1 = ledger.add_task("Task for A")
    t2 = ledger.add_task("Task for B")
    t3 = ledger.add_task("Another for A")
    ledger.claim_task(t1.id, "alpha")
    ledger.claim_task(t3.id, "alpha")
    ledger.claim_task(t2.id, "beta")
    alpha_tasks = ledger.list_tasks(agent="alpha")
    assert len(alpha_tasks) == 2
    assert all(t.agent == "alpha" for t in alpha_tasks)


def test_list_sprints(ledger):
    ledger.create_sprint("Sprint A")
    ledger.create_sprint("Sprint B")
    sprints = ledger.list_sprints()
    assert len(sprints) == 2


def test_history_returns_list(ledger):
    ledger.add_task("Something")
    # History might be empty if not in a git repo — that's fine
    h = ledger.history()
    assert isinstance(h, list)


def test_complete_task_without_note(ledger):
    t = ledger.add_task("Silent task")
    done = ledger.complete_task(t.id)
    assert done.status == "done"
    assert done.notes == []
