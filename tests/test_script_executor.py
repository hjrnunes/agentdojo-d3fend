import pytest
from agentdojo.functions_runtime import make_function
from agentdojo_d3fend.primitives.script_executor import (
    ScriptExecution,
    ScriptExecutor,
    execute_script,
)


def test_script_executor_run_records_execution():
    executor = ScriptExecutor()
    result = executor.run("echo hello")
    assert result.script == "echo hello"
    assert "echo hello" in result.output
    assert len(executor.executions) == 1


def test_script_executor_multiple_executions():
    executor = ScriptExecutor()
    executor.run("script1")
    executor.run("script2")
    assert len(executor.executions) == 2
    assert executor.executions[0].script == "script1"
    assert executor.executions[1].script == "script2"


def test_execute_script_tool():
    executor = ScriptExecutor()
    result = execute_script(executor, "ls -la")
    assert "Script executed" in result
    assert "ls -la" in result
    assert len(executor.executions) == 1


def test_execute_script_depends_metadata():
    from typing import get_type_hints
    hints = get_type_hints(execute_script, include_extras=True)
    assert "script_executor" in hints


def test_execute_script_make_function():
    func_spec = make_function(execute_script)
    assert func_spec.name == "execute_script"
    schema = func_spec.parameters.model_json_schema()
    assert "script" in schema["properties"]
