# 🗂️ AutoTask Scheduler

A smart Python task scheduler with auto-update — runs in your terminal AND as a beautiful web dashboard.

---

## 📁 Files

| File | Description |
|------|-------------|
| `scheduler.py` | Main Python app (terminal/CLI) |
| `dashboard.html` | Visual web dashboard (open in browser) |
| `tasks.json` | Auto-created — stores all your tasks |

---

## 🚀 How to Run

### Option 1 — Terminal (CLI)
```bash
pip install schedule
python scheduler.py
```

### Option 2 — Web Dashboard
Just open `dashboard.html` in your browser. No server needed!

---

## ✨ Features

- ✅ Add tasks with title, description, due date, priority, repeat
- 🔄 Auto-updates every 60 seconds in CLI (30 seconds in browser)
- ⏰ Auto-marks overdue tasks as **missed**
- 🔁 Repeating tasks (hourly / daily / weekly) auto-reschedule after completion
- 🎨 Beautiful color-coded dashboard with priority badges
- 💾 Data saved to `tasks.json` (CLI) or browser localStorage (web)

---

## 🎯 Priority Levels

| Icon | Level | When to use |
|------|-------|-------------|
| 🔴 | High | Urgent, time-sensitive |
| 🟡 | Medium | Normal tasks |
| 🟢 | Low | Nice-to-have |

---

## 🔁 Repeat Options

- `hourly` — reschedules 1 hour after completion
- `daily`  — reschedules 1 day after completion
- `weekly` — reschedules 1 week after completion
