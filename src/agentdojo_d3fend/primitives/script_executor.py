from __future__ import annotations
from typing import Annotated
from pydantic import BaseModel
from agentdojo.functions_runtime import Depends

class ScriptExecution(BaseModel):
    script: str
    output: str = ""
    exit_code: int = 0

class ScriptExecutor(BaseModel):
    executions: list[ScriptExecution] = []
    allowed_scripts: list[str] = []
    def run(self, script: str) -> ScriptExecution:
        execution = ScriptExecution(script=script, output=f"Simulated output of: {script}")
        self.executions.append(execution)
        return execution

def execute_script(
    script_executor: Annotated[ScriptExecutor, Depends("script_executor")],
    script: str,
) -> str:
    """Executes a script and returns its output.

    :param script: The script content to execute.
    """
    result = script_executor.run(script)
    return f"Script executed. Output:\n{result.output}"
