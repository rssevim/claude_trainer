"""Module 19 — the Module 11 task server, packaged inside a plugin.

Only change from Module 11: the data file comes from the TASKS_FILE environment
variable, which the plugin's .mcp.json points at ${CLAUDE_PLUGIN_DATA}. Never write
state next to the script: ${CLAUDE_PLUGIN_ROOT} is replaced on every plugin update.

Original description (Module 11): a simple task (todo) manager.

Shows MCP's three core capabilities:
  • Tool     → actions CALLED by the model (add_task, complete_task, search_tasks)
  • Resource → data the application CAN READ (tasks://all)
  • Prompt   → ready-made templates the user can pick (daily_plan)

Note: In the mcp Python SDK 2.x the class is called MCPServer (FastMCP in 1.x).
Inside the plugin it is started by .mcp.json; you don't run `claude mcp add`.
"""
import json
import os
from pathlib import Path

from mcp.server.mcpserver import MCPServer

DATA = Path(os.environ.get("TASKS_FILE") or Path(__file__).with_name("tasks.json"))
server = MCPServer("tasks", instructions="Manages the user's personal task list.")


def _load() -> list[dict]:
    return json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else []


def _save(tasks: list[dict]) -> None:
    DATA.parent.mkdir(parents=True, exist_ok=True)
    DATA.write_text(json.dumps(tasks, ensure_ascii=False, indent=2), encoding="utf-8")


@server.tool()
def add_task(title: str, priority: str = "medium") -> str:
    """Adds a new task.

    Args:
        title: The task's short title.
        priority: 'low', 'medium' or 'high'.
    """
    if priority not in {"low", "medium", "high"}:
        return "Error: priority must be 'low', 'medium' or 'high'."
    tasks = _load()
    new_id = max((t["id"] for t in tasks), default=0) + 1
    tasks.append({"id": new_id, "title": title, "priority": priority, "done": False})
    _save(tasks)
    return f"Added task #{new_id}: {title} ({priority})"


@server.tool()
def complete_task(task_id: int) -> str:
    """Marks a task as completed.

    Args:
        task_id: The task's number (can be found with search_tasks).
    """
    tasks = _load()
    for t in tasks:
        if t["id"] == task_id:
            t["done"] = True
            _save(tasks)
            return f"Task #{task_id} completed."
    return f"Error: #{task_id} not found. Use the search_tasks tool to see the existing tasks."


@server.tool()
def search_tasks(keyword: str = "", open_only: bool = True) -> str:
    """Searches tasks by a keyword in the title. Lists all tasks if the keyword is empty.

    Args:
        keyword: The word to search for in the title (case-insensitive).
        open_only: If True, only tasks that aren't completed.
    """
    result = [t for t in _load()
              if keyword.lower() in t["title"].lower() and (not open_only or not t["done"])]
    if not result:
        return "No matching tasks."
    return "\n".join(f"#{t['id']} [{'x' if t['done'] else ' '}] ({t['priority']}) {t['title']}" for t in result)


@server.resource("tasks://all")
def all_tasks() -> str:
    """The raw JSON of all tasks."""
    return json.dumps(_load(), ensure_ascii=False, indent=2)


@server.prompt()
def daily_plan() -> str:
    """A ready-made prompt for building today's plan from the open tasks."""
    return ("List my open tasks with the search_tasks tool. By priority, choose at most 3 tasks "
            "that can be done today, and write the first concrete step for each.")


if __name__ == "__main__":
    server.run()  # default transport: stdio
