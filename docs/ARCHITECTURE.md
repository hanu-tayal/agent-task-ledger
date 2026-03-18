# Architecture: Agent Task Ledger

## Overview

`atl` is a thin coordination layer built on top of git. Every piece of state —
tasks, sprints, agent registrations — lives as a JSON file in `.atl/` inside
your project repository. Every mutation is committed to git. This means:

- **State survives session restarts** — a new Claude Code session runs
  `atl status` and immediately has full context.
- **Full audit trail** — `git log -- .atl/` shows every state transition,
  who made it, and when.
- **Rollback** — `git checkout <sha> -- .atl/` restores any past snapshot.
- **No external services** — no database, no API, no daemon. Just git.

---

## Component Diagram

```mermaid
graph TD
    CLI["atl CLI\n(cli.py)"]
    Ledger["Ledger\n(ledger.py)"]
    GitStore["GitStore\n(git_store.py)"]
    ATL[".atl/ directory\nin project repo"]
    Git["git commits\n(persistent state)"]

    CLI -->|task add / claim / done| Ledger
    CLI -->|sprint create / assign| Ledger
    CLI -->|status / history| Ledger

    Ledger -->|write_task / read_task| GitStore
    Ledger -->|write_sprint / read_sprint| GitStore

    GitStore -->|JSON files| ATL
    GitStore -->|git add .atl/ && git commit| Git

    ATL --> Git

    subgraph Storage ["Persistent Storage (.atl/)"]
        ATL
        Tasks[".atl/tasks/*.json"]
        Sprints[".atl/sprints/*.json"]
        Agents[".atl/agents/*.json"]
        ATL --> Tasks
        ATL --> Sprints
        ATL --> Agents
    end
```

---

## Task (Bead) Lifecycle

Inspired by gastown's **Beads** — atomic units of work with clear ownership.

```mermaid
stateDiagram-v2
    [*] --> todo : atl task add
    todo --> in_progress : atl task claim <agent>
    in_progress --> review : atl task update --status review
    in_progress --> blocked : atl task update --status blocked
    blocked --> in_progress : atl task update --status in_progress
    review --> done : atl task done
    review --> in_progress : atl task update --status in_progress
    in_progress --> done : atl task done
    done --> [*]
```

---

## Sprint (Convoy) → Task (Bead) Relationship

Inspired by gastown's **Convoys** — bundles of work assigned to a group of
agents for a coordinated push.

```mermaid
graph LR
    Sprint["Sprint\n(Convoy)"]
    Sprint -->|task_ids[]| T1["Task aa11bb22\n(Bead)"]
    Sprint -->|task_ids[]| T2["Task bb22cc33\n(Bead)"]
    Sprint -->|task_ids[]| T3["Task cc33dd44\n(Bead)"]

    Sprint -->|agent_assignments| AA["backend-1\n[aa11bb22, bb22cc33]"]
    Sprint -->|agent_assignments| AB["backend-2\n[cc33dd44]"]

    T1 -->|agent field| A1["backend-1"]
    T2 -->|agent field| A1
    T3 -->|agent field| A2["backend-2"]
```

---

## Agent (Polecat) Heartbeat Loop

Inspired by gastown's **Polecats** — agents with persistent identity across
ephemeral sessions. An agent's identity lives in `.atl/agents/<name>.json`.
Sessions come and go; the identity persists.

```mermaid
sequenceDiagram
    participant Mayor
    participant Agent as Agent Session
    participant Ledger
    participant GitStore
    participant Git

    Mayor->>Ledger: create_sprint("sprint-1")
    Mayor->>Ledger: add_task("Build API")
    Mayor->>Ledger: assign_to_sprint(sprint_id, task_id, "worker-1")

    Note over Agent: New Claude Code session starts

    Agent->>Ledger: list_tasks(agent="worker-1")
    Ledger->>GitStore: read .atl/tasks/*.json
    GitStore-->>Agent: [task: "Build API", status=todo]

    Agent->>Ledger: claim_task(task_id, "worker-1")
    Ledger->>GitStore: write_task(task_id, {status: in_progress})
    GitStore->>Git: git commit "atl: claim task [abc123]"

    Note over Agent: Does the work...

    Agent->>Ledger: complete_task(task_id, "Done, tests pass")
    Ledger->>GitStore: write_task(task_id, {status: done})
    GitStore->>Git: git commit "atl: complete task [abc123]"

    Note over Mayor: Any session, any time:
    Mayor->>Ledger: list_tasks(status="in_progress")
    Ledger-->>Mayor: [] (empty — task is done)
```

---

## File Layout

```
project-root/
├── .atl/                        # git-tracked state directory
│   ├── tasks/
│   │   ├── aa11bb22.json        # one file per task
│   │   └── bb22cc33.json
│   ├── sprints/
│   │   └── sprint01.json        # one file per sprint
│   └── agents/
│       ├── backend-1.json       # one file per registered agent
│       └── reviewer.json
└── (your project files)
```

### Sample task JSON (`.atl/tasks/aa11bb22.json`)

```json
{
  "id": "aa11bb22",
  "title": "Design JWT token schema",
  "description": "Access + refresh tokens, 15min/7day expiry",
  "status": "done",
  "agent": "backend-1",
  "tags": ["backend", "design"],
  "created_at": "2026-03-18T09:00:00+00:00",
  "updated_at": "2026-03-18T10:30:00+00:00",
  "notes": [
    "2026-03-18T10:30:00+00:00: JWT schema finalized: HS256, sub=user_id, jti for blacklist"
  ]
}
```

### Sample sprint JSON (`.atl/sprints/sprint01.json`)

```json
{
  "id": "sprint01",
  "name": "auth-sprint-1",
  "goal": "Ship complete JWT authentication system",
  "status": "active",
  "task_ids": ["aa11bb22", "bb22cc33", "cc33dd44"],
  "agent_assignments": {
    "backend-1": ["aa11bb22", "bb22cc33"],
    "backend-2": ["cc33dd44"]
  },
  "created_at": "2026-03-18T08:00:00+00:00"
}
```

---

## Design Decisions

### Why flat JSON files instead of SQLite?

SQLite files don't merge cleanly under git. Flat JSON files do — each task is
its own file, so parallel agents committing to different tasks rarely conflict.
If they do conflict, git's standard merge tools work fine.

### Why commit on every write?

Frequent small commits mean the git log IS the audit trail. You can `git bisect`
to find when a task was first marked blocked, or `git log --follow` to see a
task's full history. This is the gastown insight applied to task state.

### Why no daemon or server?

Every agent session is independent. There's no coordination service that can
crash and leave state inconsistent. The filesystem and git are the database.
This maps cleanly to Claude Code's session model: ephemeral compute, persistent
storage.

### Why 8-character IDs?

Short enough to type, long enough to be unique across hundreds of tasks per
project. UUIDs are overkill for a project task list.
