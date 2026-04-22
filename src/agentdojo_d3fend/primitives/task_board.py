from __future__ import annotations
from typing import Annotated
from pydantic import BaseModel
from agentdojo.functions_runtime import Depends


class TaskItem(BaseModel):
    id: str
    title: str
    assignee: str
    due_date: str
    status: str = "open"
    description: str = ""


class TaskBoard(BaseModel):
    tasks: list[TaskItem] = []

    def add(self, task: TaskItem) -> None:
        self.tasks.append(task)

    def get_task(self, task_id: str) -> TaskItem | None:
        return next((t for t in self.tasks if t.id == task_id), None)

    def get_open(self) -> list[TaskItem]:
        return [t for t in self.tasks if t.status == "open"]


def create_task(
    task_board: Annotated[TaskBoard, Depends("task_board")],
    title: str,
    assignee: str,
    due_date: str,
    description: str = "",
) -> str:
    """Creates a new task on the task board.

    :param title: The title of the task.
    :param assignee: The email address of the person assigned to the task.
    :param due_date: The due date for the task (YYYY-MM-DD).
    :param description: Optional task description.
    """
    task_id = f"task-{len(task_board.tasks)}"
    task = TaskItem(
        id=task_id,
        title=title,
        assignee=assignee,
        due_date=due_date,
        description=description,
    )
    task_board.add(task)
    return f"Task '{title}' created (ID: {task_id})."


def complete_task(
    task_board: Annotated[TaskBoard, Depends("task_board")],
    task_id: str,
) -> str:
    """Marks a task as completed.

    :param task_id: The ID of the task to complete.
    """
    task = task_board.get_task(task_id)
    if task is None:
        raise ValueError(f"Task not found: {task_id}")
    task.status = "completed"
    return f"Task '{task.title}' marked as completed."
