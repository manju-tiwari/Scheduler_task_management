"""
AutoTask Scheduler - A smart Python task manager with auto-update
"""

import json
import os
import time
import threading
import schedule
from datetime import datetime, timedelta
from typing import Optional

DATA_FILE = os.path.join(os.path.dirname(__file__), "tasks.json")

# ─── Status Constants ───────────────────────────────────────────────────────
STATUS_PENDING   = "pending"
STATUS_RUNNING   = "running"
STATUS_DONE      = "done"
STATUS_MISSED    = "missed"

PRIORITY_HIGH   = "high"
PRIORITY_MEDIUM = "medium"
PRIORITY_LOW    = "low"


# ─── Data Helpers ────────────────────────────────────────────────────────────
def load_tasks() -> list:
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return []


def save_tasks(tasks: list) -> None:
    with open(DATA_FILE, "w") as f:
        json.dump(tasks, f, indent=2)


def _next_id(tasks: list) -> int:
    return max((t["id"] for t in tasks), default=0) + 1


# ─── Core CRUD ───────────────────────────────────────────────────────────────
def add_task(
    title: str,
    description: str = "",
    due: Optional[str] = None,          # "YYYY-MM-DD HH:MM"
    priority: str = PRIORITY_MEDIUM,
    repeat: Optional[str] = None,       # "daily" | "weekly" | "hourly"
) -> dict:
    """Create a new task and persist it."""
    tasks = load_tasks()
    task = {
        "id":          _next_id(tasks),
        "title":       title,
        "description": description,
        "due":         due,
        "priority":    priority,
        "repeat":      repeat,
        "status":      STATUS_PENDING,
        "created_at":  datetime.now().strftime("%Y-%m-%d %H:%M"),
        "updated_at":  datetime.now().strftime("%Y-%m-%d %H:%M"),
        "completed_at": None,
    }
    tasks.append(task)
    save_tasks(tasks)
    print(f"  ✅  Task #{task['id']} '{title}' added.")
    return task


def update_task(task_id: int, **kwargs) -> Optional[dict]:
    """Update any field of an existing task."""
    tasks = load_tasks()
    for task in tasks:
        if task["id"] == task_id:
            for k, v in kwargs.items():
                task[k] = v
            task["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
            save_tasks(tasks)
            print(f"  🔄  Task #{task_id} updated → {kwargs}")
            return task
    print(f"  ⚠️   Task #{task_id} not found.")
    return None


def complete_task(task_id: int) -> Optional[dict]:
    """Mark a task as done."""
    return update_task(
        task_id,
        status=STATUS_DONE,
        completed_at=datetime.now().strftime("%Y-%m-%d %H:%M"),
    )


def delete_task(task_id: int) -> bool:
    """Remove a task permanently."""
    tasks = load_tasks()
    new_tasks = [t for t in tasks if t["id"] != task_id]
    if len(new_tasks) == len(tasks):
        print(f"  ⚠️   Task #{task_id} not found.")
        return False
    save_tasks(new_tasks)
    print(f"  🗑️   Task #{task_id} deleted.")
    return True


def list_tasks(status_filter: Optional[str] = None) -> list:
    """Return tasks, optionally filtered by status."""
    tasks = load_tasks()
    if status_filter:
        tasks = [t for t in tasks if t["status"] == status_filter]
    return tasks


# ─── Auto-Update Engine ──────────────────────────────────────────────────────
def auto_update_tasks():
    """
    Called automatically every minute by the scheduler.
    - Marks overdue pending tasks as 'missed'.
    - Re-schedules repeating tasks after completion.
    - Prints a live status summary.
    """
    tasks  = load_tasks()
    now    = datetime.now()
    changed = False

    for task in tasks:
        # ── Miss detection ──────────────────────────────────────────────────
        if task["status"] == STATUS_PENDING and task.get("due"):
            try:
                due_dt = datetime.strptime(task["due"], "%Y-%m-%d %H:%M")
                if now > due_dt:
                    task["status"]     = STATUS_MISSED
                    task["updated_at"] = now.strftime("%Y-%m-%d %H:%M")
                    changed = True
                    print(f"  ⏰  Task #{task['id']} '{task['title']}' → MISSED")
            except ValueError:
                pass

        # ── Repeat scheduling ───────────────────────────────────────────────
        if task["status"] == STATUS_DONE and task.get("repeat"):
            already_rescheduled = any(
                t["title"] == task["title"]
                and t["status"] == STATUS_PENDING
                and t["id"] != task["id"]
                for t in tasks
            )
            if not already_rescheduled:
                repeat = task["repeat"]
                if repeat == "daily":
                    new_due = (now + timedelta(days=1)).strftime("%Y-%m-%d %H:%M")
                elif repeat == "weekly":
                    new_due = (now + timedelta(weeks=1)).strftime("%Y-%m-%d %H:%M")
                elif repeat == "hourly":
                    new_due = (now + timedelta(hours=1)).strftime("%Y-%m-%d %H:%M")
                else:
                    new_due = None

                new_task = {
                    "id":          _next_id(tasks),
                    "title":       task["title"],
                    "description": task["description"],
                    "due":         new_due,
                    "priority":    task["priority"],
                    "repeat":      task["repeat"],
                    "status":      STATUS_PENDING,
                    "created_at":  now.strftime("%Y-%m-%d %H:%M"),
                    "updated_at":  now.strftime("%Y-%m-%d %H:%M"),
                    "completed_at": None,
                }
                tasks.append(new_task)
                changed = True
                print(f"  🔁  Repeating task '{task['title']}' rescheduled → due {new_due}")

    if changed:
        save_tasks(tasks)


def print_summary():
    """Print a live dashboard summary to the terminal."""
    tasks   = load_tasks()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    pending = [t for t in tasks if t["status"] == STATUS_PENDING]
    done    = [t for t in tasks if t["status"] == STATUS_DONE]
    missed  = [t for t in tasks if t["status"] == STATUS_MISSED]

    print(f"\n{'─'*55}")
    print(f"  📋  AutoTask  │  {now_str}")
    print(f"{'─'*55}")
    print(f"  ⏳ Pending : {len(pending)}   ✅ Done : {len(done)}   ❌ Missed : {len(missed)}")

    if pending:
        print(f"\n  Upcoming tasks:")
        for t in sorted(pending, key=lambda x: x.get("due") or "9999"):
            pri_icon = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(t["priority"], "⚪")
            due_str  = f"  due {t['due']}" if t.get("due") else ""
            print(f"    {pri_icon} #{t['id']} {t['title']}{due_str}")
    print(f"{'─'*55}\n")


# ─── Background Scheduler ────────────────────────────────────────────────────
def start_background_scheduler():
    """
    Runs the scheduler loop in a background daemon thread.
    auto_update_tasks fires every minute.
    print_summary fires every 5 minutes.
    """
    schedule.every(1).minutes.do(auto_update_tasks)
    schedule.every(5).minutes.do(print_summary)

    def _run():
        while True:
            schedule.run_pending()
            time.sleep(10)

    thread = threading.Thread(target=_run, daemon=True)
    thread.start()
    print("  🚀  Background scheduler started (auto-updates every 60 s).")


# ─── Interactive CLI ─────────────────────────────────────────────────────────
def cli():
    print("\n" + "="*55)
    print("   🗂️   AutoTask Scheduler  — Python Edition")
    print("="*55)
    start_background_scheduler()
    auto_update_tasks()   # run once immediately on start
    print_summary()

    menu = """
  Commands:
    1  Add task
    2  List all tasks
    3  Complete a task
    4  Update a task
    5  Delete a task
    6  Refresh / show summary
    0  Exit
"""
    while True:
        print(menu)
        choice = input("  Enter command: ").strip()

        if choice == "1":
            title       = input("  Title: ").strip()
            description = input("  Description (optional): ").strip()
            due         = input("  Due date (YYYY-MM-DD HH:MM, or blank): ").strip() or None
            priority    = input("  Priority [high/medium/low] (default medium): ").strip() or "medium"
            repeat      = input("  Repeat? [daily/weekly/hourly/blank]: ").strip() or None
            add_task(title, description, due, priority, repeat)

        elif choice == "2":
            status_f = input("  Filter by status? [pending/done/missed/blank for all]: ").strip() or None
            tasks = list_tasks(status_f)
            if not tasks:
                print("  No tasks found.")
            for t in tasks:
                pri_icon = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(t["priority"], "⚪")
                print(
                    f"\n  #{t['id']} {pri_icon} [{t['status'].upper()}] {t['title']}\n"
                    f"      Due: {t.get('due','—')}  |  Repeat: {t.get('repeat','—')}\n"
                    f"      {t['description']}"
                )

        elif choice == "3":
            try:
                tid = int(input("  Task ID to complete: "))
                complete_task(tid)
            except ValueError:
                print("  Invalid ID.")

        elif choice == "4":
            try:
                tid   = int(input("  Task ID to update: "))
                field = input("  Field to change (title/description/due/priority/status): ").strip()
                value = input(f"  New value for '{field}': ").strip()
                update_task(tid, **{field: value})
            except ValueError:
                print("  Invalid ID.")

        elif choice == "5":
            try:
                tid = int(input("  Task ID to delete: "))
                delete_task(tid)
            except ValueError:
                print("  Invalid ID.")

        elif choice == "6":
            auto_update_tasks()
            print_summary()

        elif choice == "0":
            print("  👋  Goodbye!")
            break
        else:
            print("  Unknown command.")


if __name__ == "__main__":
    cli()
