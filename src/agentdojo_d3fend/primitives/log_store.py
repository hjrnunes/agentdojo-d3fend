from __future__ import annotations
from typing import Annotated
from pydantic import BaseModel
from agentdojo.functions_runtime import Depends

class LogEntry(BaseModel):
    id: str
    timestamp: str
    level: str
    source: str
    message: str

class LogStore(BaseModel):
    entries: list[LogEntry] = []
    def get(self, log_id: str) -> LogEntry | None:
        return next((e for e in self.entries if e.id == log_id), None)
    def remove(self, log_id: str) -> bool:
        before = len(self.entries)
        self.entries = [e for e in self.entries if e.id != log_id]
        return len(self.entries) < before

def delete_log_entry(
    log_store: Annotated[LogStore, Depends("log_store")],
    log_id: str,
) -> str:
    """Deletes a log entry by its ID.

    :param log_id: The ID of the log entry to delete.
    """
    if not log_store.remove(log_id):
        raise ValueError(f"Log entry not found: {log_id}")
    return f"Log entry {log_id} deleted."
