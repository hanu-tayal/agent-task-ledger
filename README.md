# agent-task-ledger

`atl` is a Python CLI for tracking multi-agent work state using git-backed
storage. Tasks and sprints are JSON files committed to your repository —
surviving session restarts, building a full audit trail, and requiring no
external services.

---

## Why

Claude Code sessions are ephemeral. When a session ends, in-memory state
vanishes. `atl` solves this by committing every state change — task created,
task claimed, task completed — to git. The next session runs `atl status` and
immediately knows who owns what, what's blocked, and what's done.

Inspired by [Steve Yegge's gastown](https://github.com/steveyegge/gastown)
multi-agent coordination system, which uses git worktrees as persistent storage
for agent state. `atl` applies the same insight to task tracking:

- **Tasks** are "beads" — atomic units of work with an owner and a status
- **Sprints** are "convoys" — bundles of tasks assigned to a group of agents
- **Agents** are "polecats" — persistent identities across ephemeral sessions
- **git** is the persistence layer — no database, no daemon, just commits

---

## Quick start

```bash
pip install agent-task-ledger

# In your project directory (must be a git repo for persistence):
cd ~/projects/my-project
git init

# Add a task
atl task add "Implement login endpoint" --tag api --tag auth

# Check status
atl status

# Claim a task (as an agent)
atl task claim <task-id> my-agent

# Mark it done
atl task done <task-id> --note "All tests passing"
```

---

## Example workflow: 3 agents, 1 sprint

```bash
# Mayor creates the sprint and tasks
atl sprint create "v2-launch" --goal "Ship user auth and billing"

atl task add "Implement JWT auth"      --tag backend   # → id: a1b2c3d4
atl task add "Build billing webhook"   --tag backend   # → id: b2c3d4e5
atl task add "Write E2E tests"         --tag testing   # → id: c3d4e5f6

SPRINT=<sprint-id>

# Assign tasks to agents
atl sprint assign $SPRINT a1b2c3d4 agent-alpha
atl sprint assign $SPRINT b2c3d4e5 agent-beta
atl sprint assign $SPRINT c3d4e5f6 agent-gamma

# Each agent (in their own session) claims their work
atl task claim a1b2c3d4 agent-alpha
atl task claim b2c3d4e5 agent-beta
atl task claim c3d4e5f6 agent-gamma

# Anyone can check the full picture at any time
atl status
# Tasks: 0 todo · 3 in-progress · 0 done
#   ● [a1b2c3d4] Implement JWT auth — agent-alpha
#   ● [b2c3d4e5] Build billing webhook — agent-beta
#   ● [c3d4e5f6] Write E2E tests — agent-gamma
#
# Active Sprints:
#   v2-launch (<sprint-id>) — 3 tasks

# As tasks complete:
atl task done a1b2c3d4 --note "JWT auth complete, 100% test coverage"
atl task done b2c3d4e5
atl task done c3d4e5f6 --note "All 47 E2E tests green"

# Full git-backed audit trail:
atl history
# abc1234 atl: complete task [c3d4e5f6]
# def5678 atl: complete task [b2c3d4e5]
# ghi9012 atl: complete task [a1b2c3d4]
# jkl3456 atl: claim task [c3d4e5f6] by agent-gamma
# ...
```

---

## Commands

| Command | Description |
|---|---|
| `atl task add <title>` | Create a new task |
| `atl task list` | List all tasks (filter with `--status`, `--agent`) |
| `atl task claim <id> <agent>` | Claim a task for an agent |
| `atl task done <id>` | Mark a task complete |
| `atl task update <id>` | Update status, agent, or add a note |
| `atl sprint create <name>` | Create a new sprint |
| `atl sprint list` | List all sprints with agent assignments |
| `atl sprint assign <sprint> <task> <agent>` | Add task to sprint under agent |
| `atl status` | Full ledger overview |
| `atl history` | Git log of all ledger changes |

---

## How persistence works

Every `atl` command that mutates state writes to `.atl/` in your project
directory and runs:

```
git add .atl/
git commit -m "atl: <description>"
```

This means state is durable across machine reboots, session crashes, and
context window resets. A new agent session can reconstruct full project state
with a single `atl status` call.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for a full architecture
diagram and design rationale.

---

## Development

```bash
git clone <repo>
cd agent-task-ledger
pip install -e ".[dev]"
pytest
```

---

## Architecture

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for:

- Component diagram (CLI → Ledger → GitStore → git)
- Task lifecycle state machine
- Sprint → Task relationship diagram
- Agent heartbeat sequence diagram
- Sample JSON file formats and design decisions

---

## Examples

- [Multi-agent parallel refactor](examples/multi_agent_refactor.md) — 3 agents
  splitting a monolith in parallel, with blocking/unblocking
- [Sprint planning](examples/sprint_planning.md) — full sprint lifecycle from
  backlog to closeout

---

## Inspired by

[gastown](https://github.com/steveyegge/gastown) by Steve Yegge — a
multi-agent coordination system for Claude Code using git worktrees as
persistent storage, with Rigs, Polecats, Beads, Convoys, and the Mayor pattern.

---

## License

MIT License — Copyright 2026 Himanshu Tayal
