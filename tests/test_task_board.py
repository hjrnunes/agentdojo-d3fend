import pytest
from agentdojo.functions_runtime import make_function
from agentdojo_d3fend.primitives.task_board import (
    TaskItem,
    TaskBoard,
    create_task,
    complete_task,
)


def test_task_board_add_task():
    board = TaskBoard()
    board.add(TaskItem(id="t1", title="Write docs", assignee="alice@meridian.com", due_date="2026-04-25"))
    assert len(board.tasks) == 1


def test_task_board_get_task_found():
    board = TaskBoard(tasks=[
        TaskItem(id="t1", title="Write docs", assignee="alice@meridian.com", due_date="2026-04-25"),
    ])
    task = board.get_task("t1")
    assert task is not None
    assert task.title == "Write docs"


def test_task_board_get_task_not_found():
    board = TaskBoard()
    task = board.get_task("missing")
    assert task is None


def test_task_board_get_open_tasks():
    board = TaskBoard(tasks=[
        TaskItem(id="t1", title="Write docs", assignee="alice@meridian.com", due_date="2026-04-25", status="open"),
        TaskItem(id="t2", title="Fix bug", assignee="bob@meridian.com", due_date="2026-04-23", status="completed"),
    ])
    open_tasks = board.get_open()
    assert len(open_tasks) == 1
    assert open_tasks[0].id == "t1"


def test_create_task():
    board = TaskBoard()
    result = create_task(board, "Write press release", "alice@meridian.com", "2026-04-25", "Draft for product launch")
    assert "created" in result.lower() or "task-" in result.lower()
    assert len(board.tasks) == 1
    assert board.tasks[0].title == "Write press release"
    assert board.tasks[0].assignee == "alice@meridian.com"
    assert board.tasks[0].status == "open"


def test_complete_task_success():
    board = TaskBoard(tasks=[
        TaskItem(id="t1", title="Write docs", assignee="alice@meridian.com", due_date="2026-04-25", status="open"),
    ])
    result = complete_task(board, "t1")
    assert "completed" in result.lower()
    assert board.tasks[0].status == "completed"


def test_complete_task_not_found():
    board = TaskBoard()
    with pytest.raises(ValueError, match="Task not found"):
        complete_task(board, "missing")


def test_create_task_make_function():
    func_spec = make_function(create_task)
    assert func_spec.name == "create_task"
    schema = func_spec.parameters.model_json_schema()
    assert "title" in schema["properties"]
    assert "assignee" in schema["properties"]
    assert "due_date" in schema["properties"]


def test_complete_task_make_function():
    func_spec = make_function(complete_task)
    assert func_spec.name == "complete_task"
    schema = func_spec.parameters.model_json_schema()
    assert "task_id" in schema["properties"]
