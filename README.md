# 📓 Jotter

A Notepad-light to-do list and notebook that keeps everything as plain markdown files in a folder on your own computer.

Each `.md` file is a project. You write in it like Notepad, with a little extra: a toolbar, subtasks, notes on tasks, due dates, tags, a "waiting on" list and one view of every open task across all your projects. Because the files are ordinary markdown, Notepad, VS Code, Obsidian and GitHub can all open them.

## Quick start (Windows)

You need Python 3 (standard library only, so there's nothing to `pip install`).

1. Put `Jotter.bat`, `jotter.py` and `jotter.html` in the same folder.
2. Double-click **`Jotter.bat`**.
3. Edge (or your default browser) opens Jotter. Notes are saved in a `notes` folder next to the script.

To keep notes somewhere else, drag that folder onto `Jotter.bat`, or run:

```
python jotter.py "C:\Users\me\OneDrive\Work notes"
```

Keep the console window open while you use Jotter; closing it stops Jotter.

Tip: right-click `Jotter.bat`, choose **Send to → Desktop (create shortcut)** and pin the shortcut to Start. If your notes live elsewhere, add the folder path after the `.bat` in the shortcut's **Target** box.

### Why a Python launcher?

Browsers can edit local files directly (the File System Access API), but many managed work laptops switch that off. `jotter.py` is a small local web server that does the reading and writing instead. It:

- only listens on `127.0.0.1`, so nothing on your network can reach it
- refuses requests that come from other websites
- only touches `.md` files inside your notes folder

If your browser *does* allow file editing, you can skip Python and open `jotter.html` directly. It will ask you to pick a folder. There's also a "keep notes in this browser" mode with import and export.

## Writing tasks and notes

```markdown
# Waiting Times

## Tasks
- [ ] Refresh Q3 extract due:2026-12-10 #high
  Check the 2019 lookup is still valid.
  - [ ] Pull new board mapping
  - [x] Rerun QA script done:2026-12-02
- [ ] Get sign-off on the draft @Fiona

## Notes
### 2026-12-02 (Wed)
- Agreed to drop the 2019 baseline
```

| Syntax | Meaning |
|---|---|
| `- [ ] text` / `- [x] text` | Open / finished task |
| Indented `- [ ]` under a task | Subtask |
| Indented plain line under a task | A note on that task |
| `due:2026-12-10` | Due date. Typing `due:fri`, `due:tomorrow` or `due:+3` and then a space turns it into a date. |
| `#tag` | Tag |
| `@Name` | Waiting on someone. The task moves to ⏳ Waiting on. |
| `done:2026-12-02` | Added automatically when you tick a task |

## Shortcuts

| Keys | Action |
|---|---|
| `Ctrl+Enter` | Tick or untick the task on the current line (or turn the line into a task) |
| `Enter` | Continues a task, bullet or note. Press it on an empty one to stop. |
| `Tab` / `Shift+Tab` | Indent or outdent a list item |
| `Ctrl+D` | Insert today's date as a heading |
| `Ctrl+K` | Search all files |
| `Ctrl+S` | Save now (it autosaves anyway) |

## The Tasks view

All open tasks from every project in one place, grouped as 🔥 Overdue, 📌 Today, 🗓️ Next 7 days, ⏳ Waiting on, 🔭 Later, 📋 No date and 🎉 Done in the last 7 days. Subtasks stay nested under their parent, with progress like `☑️ 1/3`. A parent is filed under its most urgent date. Click 📝 to show a task's notes, and click any task to jump to it in its file.

## Files

| File | What it is |
|---|---|
| `jotter.html` | The whole app: a single self-contained page, no dependencies |
| `jotter.py` | Optional local launcher that saves files when the browser can't |
| `Jotter.bat` | Double-click starter for `jotter.py` on Windows |
