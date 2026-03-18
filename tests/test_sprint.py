from atl.sprint import Sprint


def test_sprint_assign():
    s = Sprint(name="Sprint 1")
    s.assign("agent-a", "task-1")
    s.assign("agent-a", "task-2")
    s.assign("agent-b", "task-3")
    assert "task-1" in s.task_ids
    assert "task-3" in s.task_ids
    assert s.agent_assignments["agent-a"] == ["task-1", "task-2"]
    assert s.agent_assignments["agent-b"] == ["task-3"]


def test_sprint_serialization():
    s = Sprint(name="Sprint 2", goal="Ship auth")
    s.assign("agent-x", "abc123")
    d = s.to_dict()
    s2 = Sprint.from_dict(d)
    assert s2.name == "Sprint 2"
    assert s2.goal == "Ship auth"
    assert "abc123" in s2.task_ids


def test_sprint_no_duplicate_task_ids():
    s = Sprint(name="Sprint 3")
    s.assign("agent-a", "task-1")
    s.assign("agent-a", "task-1")  # duplicate assign — should be idempotent
    assert s.task_ids.count("task-1") == 1
    assert s.agent_assignments["agent-a"].count("task-1") == 1


def test_sprint_default_status():
    s = Sprint(name="Alpha Sprint")
    assert s.status == "active"


def test_sprint_multiple_agents():
    s = Sprint(name="Parallel Sprint", goal="Ship v2")
    s.assign("explorer", "t-001")
    s.assign("worker-1", "t-002")
    s.assign("worker-2", "t-003")
    s.assign("reviewer", "t-004")
    assert len(s.agent_assignments) == 4
    assert len(s.task_ids) == 4
