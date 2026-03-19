import json
from pathlib import Path
from typing import Annotated
from mcp.server.fastmcp import FastMCP
from pydantic import Field

# Initiera MCP-servern
mcp = FastMCP("Todo Server")

# Sökväg t ill tasks.json 
TASKS_FILE = Path(__file__).parent / "tasks.json"

def load_tasks():
    return json.loads(TASKS_FILE.read_text())

def save_tasks(tasks):
    TASKS_FILE.write_text(json.dumps(tasks, indent=2, ensure_ascii=False))

@mcp.tool()
def add_task(
    title: Annotated[str, Field(description="Titteln på uppgiften")],
    priority: Annotated[str, Field(description="Prioritet: hög,medel eller låg")]
) -> str:
    """Lägg till en uppgift i todo-listan."""
    tasks = load_tasks()
    task_id = len(tasks) + 1
    tasks.append({
        "id": task_id,
        "title": title,
        "priority": priority
    })
    save_tasks(tasks)
    return f"Uppgift '{title}' med prioritet '{priority}' har lagts till."

@mcp.tool()
def list_tasks(
    show_completed: Annotated[bool, Field(description="Visa även slutförda uppgifter?")]
) -> str:
    """Lista alla uppgifter i todo-listan."""
    tasks = load_tasks()
    if not show_completed:
        tasks = [task for task in tasks if not task.get("completed", False)]
    if not tasks:
        return "Inga uppgifter att visa."
    return "\n".join([f"{task['id']}. {task['title']} (Prioritet: {task['priority']})" for task in tasks])

@mcp.tool()
def complete_task(
    task_id: Annotated[int, Field(description="ID för uppgiften som ska markeras som slutförd")]
) -> str:
    """Markera en uppgift som slutförd."""
    tasks = load_tasks()
    for task in tasks:
        if task["id"] == task_id:
            task["completed"] = True
            save_tasks(tasks)
            return f"Uppgift '{task['title']}' har markerats som slutförd."
    return f"Ingen uppgift med ID {task_id} hittades."

@mcp.tool()
def delete_task(
    task_id: Annotated[int, Field(description="ID för uppgiften som ska tas bort")]
) -> str:
    """Ta bort en uppgift från todo-listan."""
    tasks = load_tasks()
    for i, task in enumerate(tasks):
        if task["id"] == task_id:
            removed_task = tasks.pop(i)
            save_tasks(tasks)
            return f"Uppgift '{removed_task['title']}' har tagits bort."
    return f"Ingen uppgift med ID {task_id} hittades."

@mcp.tool()
def get_priority_tasks(
    priority: Annotated[str, Field(description="Prioritet att filtrera på: hög, medel eller låg")]
) -> str:
    """Hämta uppgifter baserat på prioritet."""
    tasks = load_tasks()
    filtered_tasks = [task for task in tasks if task["priority"].lower() == priority.lower()]
    if not filtered_tasks:
        return f"Inga uppgifter med prioritet '{priority}' hittades."
    return "\n".join([f"{task['id']}. {task['title']} (Prioritet: {task['priority']})" for task in filtered_tasks]) 

if __name__ == "__main__":
    mcp.run(transport="stdio")

