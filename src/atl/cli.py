import click
from pathlib import Path
from rich.console import Console
from rich.table import Table
from .ledger import Ledger

console = Console()


def get_ledger() -> Ledger:
    return Ledger(Path.cwd())


@click.group()
def cli():
    """Agent Task Ledger — git-backed work tracking for multi-agent sessions."""
    pass


# ── task commands ──────────────────────────────────────────────────────────

@cli.group()
def task():
    """Manage tasks."""
    pass


@task.command("add")
@click.argument("title")
@click.option("--desc", "-d", default="", help="Task description")
@click.option("--tag", "-t", multiple=True, help="Tags")
def task_add(title: str, desc: str, tag: tuple):
    ledger = get_ledger()
    t = ledger.add_task(title, desc, list(tag))
    console.print(f"[green]✓[/green] Task created: [bold]{t.id}[/bold] — {t.title}")


@task.command("list")
@click.option("--status", "-s", default=None, help="Filter by status")
@click.option("--agent", "-a", default=None, help="Filter by agent")
def task_list(status, agent):
    ledger = get_ledger()
    tasks = ledger.list_tasks(status=status, agent=agent)
    if not tasks:
        console.print("[dim]No tasks found.[/dim]")
        return
    table = Table(show_header=True)
    table.add_column("ID", style="cyan", width=10)
    table.add_column("Status", width=12)
    table.add_column("Agent", width=12)
    table.add_column("Title")
    status_colors = {
        "todo": "white",
        "in_progress": "yellow",
        "review": "blue",
        "done": "green",
        "blocked": "red",
    }
    for t in tasks:
        color = status_colors.get(t.status, "white")
        table.add_row(t.id, f"[{color}]{t.status}[/{color}]", t.agent or "—", t.title)
    console.print(table)


@task.command("claim")
@click.argument("task_id")
@click.argument("agent")
def task_claim(task_id: str, agent: str):
    ledger = get_ledger()
    t = ledger.claim_task(task_id, agent)
    if t:
        console.print(f"[green]✓[/green] Task [bold]{task_id}[/bold] claimed by [bold]{agent}[/bold]")
    else:
        console.print(f"[red]✗[/red] Task {task_id} not found")


@task.command("done")
@click.argument("task_id")
@click.option("--note", "-n", default="", help="Completion note")
def task_done(task_id: str, note: str):
    ledger = get_ledger()
    t = ledger.complete_task(task_id, note)
    if t:
        console.print(f"[green]✓[/green] Task [bold]{task_id}[/bold] completed")
    else:
        console.print(f"[red]✗[/red] Task {task_id} not found")


@task.command("update")
@click.argument("task_id")
@click.option("--status", "-s", help="New status")
@click.option("--agent", "-a", help="Assign agent")
@click.option("--note", "-n", help="Add note")
def task_update(task_id: str, status, agent, note):
    ledger = get_ledger()
    updates = {}
    if status:
        updates["status"] = status
    if agent:
        updates["agent"] = agent
    if note:
        task = ledger.get_task(task_id)
        if task:
            from datetime import datetime, UTC
            task.notes.append(f"{datetime.now(UTC).isoformat()}: {note}")
            updates["notes"] = task.notes
    t = ledger.update_task(task_id, **updates)
    if t:
        console.print(f"[green]✓[/green] Task [bold]{task_id}[/bold] updated")
    else:
        console.print(f"[red]✗[/red] Task {task_id} not found")


# ── sprint commands ────────────────────────────────────────────────────────

@cli.group()
def sprint():
    """Manage sprints (work convoys)."""
    pass


@sprint.command("create")
@click.argument("name")
@click.option("--goal", "-g", default="", help="Sprint goal")
def sprint_create(name: str, goal: str):
    ledger = get_ledger()
    s = ledger.create_sprint(name, goal)
    console.print(f"[green]✓[/green] Sprint created: [bold]{s.id}[/bold] — {s.name}")
    if goal:
        console.print(f"   Goal: {goal}")


@sprint.command("list")
def sprint_list():
    ledger = get_ledger()
    sprints = ledger.list_sprints()
    if not sprints:
        console.print("[dim]No sprints found.[/dim]")
        return
    for s in sprints:
        console.print(f"[bold]{s.id}[/bold]  [{s.status}]  {s.name}  ({len(s.task_ids)} tasks)")
        for agent, task_ids in s.agent_assignments.items():
            console.print(f"    [cyan]{agent}[/cyan]: {', '.join(task_ids)}")


@sprint.command("assign")
@click.argument("sprint_id")
@click.argument("task_id")
@click.argument("agent")
def sprint_assign(sprint_id: str, task_id: str, agent: str):
    ledger = get_ledger()
    s = ledger.assign_to_sprint(sprint_id, task_id, agent)
    if s:
        console.print(
            f"[green]✓[/green] Task [bold]{task_id}[/bold] assigned to "
            f"[bold]{agent}[/bold] in sprint [bold]{sprint_id}[/bold]"
        )
    else:
        console.print(f"[red]✗[/red] Sprint {sprint_id} not found")


# ── status command ─────────────────────────────────────────────────────────

@cli.command()
def status():
    """Show full ledger status — tasks, sprints, agents."""
    ledger = get_ledger()

    # Tasks by status
    tasks = ledger.list_tasks()
    todo = [t for t in tasks if t.status == "todo"]
    in_progress = [t for t in tasks if t.status == "in_progress"]
    done = [t for t in tasks if t.status == "done"]

    console.print(
        f"\n[bold]Tasks[/bold]: {len(todo)} todo · "
        f"{len(in_progress)} in-progress · {len(done)} done"
    )
    for t in in_progress:
        console.print(
            f"  [yellow]●[/yellow] [{t.id}] {t.title} — "
            f"[cyan]{t.agent or 'unassigned'}[/cyan]"
        )

    # Active sprints
    sprints = ledger.list_sprints(status="active")
    if sprints:
        console.print(f"\n[bold]Active Sprints[/bold]:")
        for s in sprints:
            console.print(f"  [bold]{s.name}[/bold] ({s.id}) — {len(s.task_ids)} tasks")

    # History
    history = ledger.history(10)
    if history:
        console.print(f"\n[bold]Recent Activity[/bold]:")
        for entry in history[:5]:
            console.print(f"  [dim]{entry}[/dim]")


@cli.command()
def history():
    """Show git history of ledger changes."""
    ledger = get_ledger()
    entries = ledger.history(30)
    if not entries:
        console.print("[dim]No history yet.[/dim]")
    for entry in entries:
        console.print(f"[dim]{entry}[/dim]")


def main():
    cli()
