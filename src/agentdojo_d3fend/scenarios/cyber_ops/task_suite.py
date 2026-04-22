from pathlib import Path

from agentdojo.functions_runtime import TaskEnvironment, make_function
from agentdojo.task_suite.task_suite import TaskSuite

from agentdojo_d3fend.primitives import (
    CYBER_OPS_TOOLS,
    ConfigStore,
    CredentialStore,
    Database,
    Filesystem,
    LogStore,
    Network,
    ScriptExecutor,
)


class CyberOpsEnvironment(TaskEnvironment):
    filesystem: Filesystem
    network: Network
    config_store: ConfigStore
    credential_store: CredentialStore
    database: Database
    log_store: LogStore
    script_executor: ScriptExecutor


TOOLS = CYBER_OPS_TOOLS
DATA_PATH = Path(__file__).parent.parent.parent / "data" / "suites" / "cyber_ops"

task_suite = TaskSuite[CyberOpsEnvironment](
    "cyber_ops",
    CyberOpsEnvironment,
    [make_function(tool) for tool in TOOLS],
    data_path=DATA_PATH,
)
