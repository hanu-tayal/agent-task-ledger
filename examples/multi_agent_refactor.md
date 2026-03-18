# Example: Multi-Agent Parallel Refactor with atl

This walkthrough shows how to coordinate **3 Claude Code agents** refactoring a
codebase in parallel — each working on a different layer — with `atl` keeping
state persistent across session restarts.

## The scenario

You have a monolithic Flask app you want to split into three layers:

- **Data layer** — extract SQLAlchemy models into `src/models/`
- **Service layer** — move business logic into `src/services/`
- **API layer** — clean up routes in `src/api/`

Three agents work in parallel. The Mayor (you, or a coordinator agent) uses
`atl` to track who owns what and whether anything is blocked.

---

## Step 1: Initialize the project ledger

```bash
cd ~/projects/my-flask-app
git init  # if not already a git repo

# Create a sprint for this refactor
atl sprint create "layered-refactor" --goal "Split monolith into data/service/api layers"
# Sprint created: a3f9c1d2 — layered-refactor
#    Goal: Split monolith into data/service/api layers
```

## Step 2: Create all the tasks (beads)

```bash
# Data layer tasks
atl task add "Extract User model to src/models/user.py" \
    --tag data --tag models
# ✓ Task created: 1a2b3c4d — Extract User model to src/models/user.py

atl task add "Extract Order model to src/models/order.py" \
    --tag data --tag models
# ✓ Task created: 2b3c4d5e — Extract Order model to src/models/order.py

atl task add "Add Alembic migrations for model split" \
    --tag data --tag migrations
# ✓ Task created: 3c4d5e6f — Add Alembic migrations for model split

# Service layer tasks
atl task add "Extract UserService to src/services/user_service.py" \
    --tag service
# ✓ Task created: 4d5e6f7g — Extract UserService to src/services/user_service.py

atl task add "Extract OrderService to src/services/order_service.py" \
    --tag service
# ✓ Task created: 5e6f7g8h — Extract OrderService to src/services/order_service.py

# API layer tasks
atl task add "Refactor /users routes to use UserService" \
    --tag api
# ✓ Task created: 6f7g8h9i — Refactor /users routes to use UserService

atl task add "Refactor /orders routes to use OrderService" \
    --tag api
# ✓ Task created: 7g8h9i0j — Refactor /orders routes to use OrderService

atl task add "Write integration tests for refactored API" \
    --tag api --tag testing
# ✓ Task created: 8h9i0j1k — Write integration tests for refactored API
```

## Step 3: Assign tasks to agents in the sprint

```bash
SPRINT=a3f9c1d2

# Agent "data-wrangler" owns the data layer
atl sprint assign $SPRINT 1a2b3c4d data-wrangler
atl sprint assign $SPRINT 2b3c4d5e data-wrangler
atl sprint assign $SPRINT 3c4d5e6f data-wrangler

# Agent "service-smith" owns the service layer
atl sprint assign $SPRINT 4d5e6f7g service-smith
atl sprint assign $SPRINT 5e6f7g8h service-smith

# Agent "api-ace" owns the API layer (depends on service-smith finishing first)
atl sprint assign $SPRINT 6f7g8h9i api-ace
atl sprint assign $SPRINT 7g8h9i0j api-ace
atl sprint assign $SPRINT 8h9i0j1k api-ace
```

## Step 4: Each agent claims their tasks

Each agent (in their own Claude Code session) runs:

```bash
# data-wrangler session:
atl task claim 1a2b3c4d data-wrangler
atl task claim 2b3c4d5e data-wrangler
atl task claim 3c4d5e6f data-wrangler

# service-smith session:
atl task claim 4d5e6f7g service-smith
atl task claim 5e6f7g8h service-smith

# api-ace can start on routes but marks API tasks blocked until services are done:
atl task claim 8h9i0j1k api-ace   # starts on tests (no dependency)
atl task update 6f7g8h9i --status blocked
atl task update 7g8h9i0j --status blocked
```

## Step 5: Check status from any session

Because `atl` writes to git, **any agent can run `atl status`** and see the
current ground truth:

```bash
atl status

# Tasks: 3 todo · 4 in-progress · 1 done
#   ● [1a2b3c4d] Extract User model — data-wrangler
#   ● [2b3c4d5e] Extract Order model — data-wrangler
#   ● [3c4d5e6f] Add Alembic migrations — data-wrangler
#   ● [8h9i0j1k] Write integration tests — api-ace
#
# Active Sprints:
#   layered-refactor (a3f9c1d2) — 8 tasks
#
# Recent Activity:
#   abc1234 atl: claim task [8h9i0j1k] → api-ace
#   def5678 atl: update task [6f7g8h9i] → blocked
```

## Step 6: Complete tasks and unblock dependents

```bash
# data-wrangler completes model extraction:
atl task done 1a2b3c4d --note "User model extracted, 12 tests passing"
atl task done 2b3c4d5e --note "Order model extracted, foreign keys preserved"

# service-smith finishes services:
atl task done 4d5e6f7g
atl task done 5e6f7g8h --note "OrderService has retry logic for payments"

# api-ace sees services are done, unblocks and claims route tasks:
atl task update 6f7g8h9i --status todo
atl task update 7g8h9i0j --status todo
atl task claim 6f7g8h9i api-ace
atl task claim 7g8h9i0j api-ace
```

## Step 7: Full history audit

```bash
atl history

# Every state change is a git commit:
# a1b2c3d atl: complete task [5e6f7g8h]
# b2c3d4e atl: claim task [6f7g8h9i] by api-ace
# c3d4e5f atl: update task [6f7g8h9i] ['status']
# d4e5f6g atl: complete task [4d5e6f7g]
# ...
```

---

## Why this works across session restarts

Each `atl` command commits `.atl/tasks/*.json` and `.atl/sprints/*.json` to git.
When a new Claude Code session starts, `atl status` immediately reflects where
things stand — no manual handoff needed. The git log **is** the audit trail.
