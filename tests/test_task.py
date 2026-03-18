from atl.task import Task


def test_task_defaults():
    t = Task(title="Fix login bug")
    assert t.status == "todo"
    assert t.agent is None
    assert len(t.id) == 8
    assert t.tags == []


def test_task_serialization():
    t = Task(title="Add auth", description="Add JWT auth", tags=["auth", "security"])
    d = t.to_dict()
    t2 = Task.from_dict(d)
    assert t2.title == t.title
    assert t2.tags == t.tags
    assert t2.id == t.id


def test_task_notes():
    t = Task(title="Refactor DB layer")
    t.notes.append("2026-03-18: started migration")
    d = t.to_dict()
    t2 = Task.from_dict(d)
    assert len(t2.notes) == 1
    assert "started migration" in t2.notes[0]


def test_task_status_transition():
    t = Task(title="Write unit tests")
    assert t.status == "todo"
    t.status = "in_progress"
    assert t.status == "in_progress"
    t.status = "review"
    assert t.status == "review"
    t.status = "done"
    assert t.status == "done"


def test_task_id_is_unique():
    ids = {Task(title=f"Task {i}").id for i in range(50)}
    assert len(ids) == 50
