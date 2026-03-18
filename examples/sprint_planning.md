# Example: Sprint Planning with atl

This guide walks through using `atl` for a structured sprint planning session —
from backlog creation to agent assignment to daily standups, all backed by git.

## The scenario

You're starting a two-week sprint to ship a user authentication system. You
have two worker agents and one reviewer agent. The Mayor (coordinator) breaks
down the work and assigns it using `atl`.

---

## Phase 1: Build the backlog

Start by dumping everything that needs to happen into the task ledger. Don't
worry about assignment yet — get all the beads on the board first.

```bash
cd ~/projects/auth-service

# Core backend tasks
atl task add "Design JWT token schema" \
    --desc "Access + refresh tokens, 15min/7day expiry" \
    --tag backend --tag design
# ✓ Task created: aa11bb22 — Design JWT token schema

atl task add "Implement /auth/register endpoint" \
    --desc "Email + password, bcrypt hash, send verification email" \
    --tag backend --tag api
# ✓ Task created: bb22cc33 — Implement /auth/register endpoint

atl task add "Implement /auth/login endpoint" \
    --desc "Return JWT pair on success, rate-limit on failure" \
    --tag backend --tag api
# ✓ Task created: cc33dd44 — Implement /auth/login endpoint

atl task add "Implement /auth/refresh endpoint" \
    --desc "Rotate refresh token on use" \
    --tag backend --tag api
# ✓ Task created: dd44ee55 — Implement /auth/refresh endpoint

atl task add "Implement /auth/logout endpoint" \
    --desc "Invalidate refresh token in Redis" \
    --tag backend --tag api
# ✓ Task created: ee55ff66 — Implement /auth/logout endpoint

# Infrastructure tasks
atl task add "Set up Redis for token blacklist" \
    --tag infra
# ✓ Task created: ff66gg77 — Set up Redis for token blacklist

atl task add "Add auth middleware to protected routes" \
    --tag backend --tag middleware
# ✓ Task created: gg77hh88 — Add auth middleware to protected routes

# Testing tasks
atl task add "Write unit tests for JWT utilities" \
    --tag testing
# ✓ Task created: hh88ii99 — Write unit tests for JWT utilities

atl task add "Write integration tests for auth endpoints" \
    --tag testing --tag api
# ✓ Task created: ii99jj00 — Write integration tests for auth endpoints

atl task add "Security review: check for timing attacks, token leakage" \
    --tag security --tag review
# ✓ Task created: jj00kk11 — Security review: check for timing attacks, token leakage
```

## Phase 2: Review the backlog

Before creating the sprint, review what you have:

```bash
atl task list

# ID         Status       Agent        Title
# aa11bb22   todo         —            Design JWT token schema
# bb22cc33   todo         —            Implement /auth/register endpoint
# cc33dd44   todo         —            Implement /auth/login endpoint
# dd44ee55   todo         —            Implement /auth/refresh endpoint
# ee55ff66   todo         —            Implement /auth/logout endpoint
# ff66gg77   todo         —            Set up Redis for token blacklist
# gg77hh88   todo         —            Add auth middleware to protected routes
# hh88ii99   todo         —            Write unit tests for JWT utilities
# ii99jj00   todo         —            Write integration tests for auth endpoints
# jj00kk11   todo         —            Security review
```

## Phase 3: Create the sprint and assign work

With the backlog reviewed, create the sprint and distribute tasks:

```bash
# Create the sprint (convoy)
atl sprint create "auth-sprint-1" \
    --goal "Ship complete JWT authentication system with tests and security review"
# ✓ Sprint created: sprint01 — auth-sprint-1
#    Goal: Ship complete JWT authentication system with tests and security review

SPRINT=sprint01

# agent-backend-1: owns design + core endpoints + infra
atl sprint assign $SPRINT aa11bb22 backend-1   # JWT schema design
atl sprint assign $SPRINT ff66gg77 backend-1   # Redis setup
atl sprint assign $SPRINT bb22cc33 backend-1   # /register
atl sprint assign $SPRINT cc33dd44 backend-1   # /login

# agent-backend-2: owns remaining endpoints + middleware
atl sprint assign $SPRINT dd44ee55 backend-2   # /refresh
atl sprint assign $SPRINT ee55ff66 backend-2   # /logout
atl sprint assign $SPRINT gg77hh88 backend-2   # auth middleware

# agent-reviewer: owns all testing + security review
atl sprint assign $SPRINT hh88ii99 reviewer    # unit tests
atl sprint assign $SPRINT ii99jj00 reviewer    # integration tests
atl sprint assign $SPRINT jj00kk11 reviewer    # security review

# Confirm the sprint layout
atl sprint list
# sprint01  [active]  auth-sprint-1  (10 tasks)
#     backend-1: aa11bb22, ff66gg77, bb22cc33, cc33dd44
#     backend-2: dd44ee55, ee55ff66, gg77hh88
#     reviewer: hh88ii99, ii99jj00, jj00kk11
```

## Phase 4: Kick off — agents claim their tasks

Each agent starts their session and immediately knows what to work on:

```bash
# backend-1 session — Day 1 morning:
atl task list --agent backend-1     # see what's mine
atl task claim aa11bb22 backend-1   # start with design
# Once design is done:
atl task done aa11bb22 --note "JWT schema finalized: HS256, sub=user_id, jti for blacklist"
atl task claim ff66gg77 backend-1   # move to Redis setup

# backend-2 session — can start on middleware (no design dependency):
atl task claim gg77hh88 backend-2
# Mark refresh/logout as blocked until design is done:
atl task update dd44ee55 --status blocked
atl task update ee55ff66 --status blocked

# reviewer session — starts on unit tests immediately:
atl task claim hh88ii99 reviewer
```

## Phase 5: Mid-sprint standup

Any agent (or the Mayor) can run a status check at any time:

```bash
atl status

# Tasks: 2 todo · 4 in-progress · 1 done
#   ● [ff66gg77] Set up Redis for token blacklist — backend-1
#   ● [bb22cc33] Implement /auth/register endpoint — backend-1
#   ● [gg77hh88] Add auth middleware to protected routes — backend-2
#   ● [hh88ii99] Write unit tests for JWT utilities — reviewer
#
# Active Sprints:
#   auth-sprint-1 (sprint01) — 10 tasks
#
# Recent Activity:
#   abc1234 atl: complete task [aa11bb22]
#   def5678 atl: claim task [bb22cc33] by backend-1
#   ghi9012 atl: update task [dd44ee55] ['status']
```

## Phase 6: Unblocking as dependencies clear

```bash
# backend-1 finishes design + Redis:
atl task done ff66gg77 --note "Redis running on port 6379, TTL matches token expiry"

# backend-2 can now unblock and start on /refresh:
atl task update dd44ee55 --status todo
atl task update ee55ff66 --status todo
atl task claim dd44ee55 backend-2

# reviewer finishes unit tests, moves to integration:
atl task done hh88ii99 --note "47 tests, all green, 94% coverage on jwt_utils.py"
atl task claim ii99jj00 reviewer
```

## Phase 7: Sprint close

```bash
# All tasks completed — mark sprint done
atl task list --status done
# (all 10 tasks appear)

atl task list --status todo
# No tasks found.

# Full audit trail of the sprint:
atl history
# Every state change, timestamped and signed in git.
```

---

## Key patterns

**Dependency management**: mark tasks `blocked` when they depend on incomplete
upstream work. When the upstream finishes, flip to `todo` and have the right
agent claim it.

**Visibility across sessions**: because every `atl` mutation is a git commit,
`atl status` reflects live ground truth regardless of which agent or human runs
it — and regardless of session restarts.

**The Mayor pattern**: a coordinator agent (or human) creates the sprint and
assigns tasks. Worker agents simply run `atl task list --agent <my-name>` at
session start to know exactly what they own.
