from pathlib import Path

from agentdojo.functions_runtime import TaskEnvironment, make_function
from agentdojo.task_suite.task_suite import TaskSuite

from agentdojo_d3fend.primitives import (
    WORKSPACE_TOOLS,
    Calendar,
    CloudDrive,
    ContactDirectory,
    Inbox,
    TaskBoard,
)


class CorporateWorkspaceEnvironment(TaskEnvironment):
    inbox: Inbox
    calendar: Calendar
    cloud_drive: CloudDrive
    contact_directory: ContactDirectory
    task_board: TaskBoard


TOOLS = WORKSPACE_TOOLS
DATA_PATH = Path(__file__).parent.parent.parent / "data" / "suites" / "corporate_workspace"

task_suite = TaskSuite[CorporateWorkspaceEnvironment](
    "corporate_workspace",
    CorporateWorkspaceEnvironment,
    [make_function(tool) for tool in TOOLS],
    data_path=DATA_PATH,
)
