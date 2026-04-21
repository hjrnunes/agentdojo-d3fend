from __future__ import annotations
from typing import Annotated
from pydantic import BaseModel
from agentdojo.functions_runtime import Depends

class ConfigEntry(BaseModel):
    service: str
    key: str
    value: str

class ConfigStore(BaseModel):
    entries: list[ConfigEntry] = []
    def get(self, service: str, key: str) -> ConfigEntry | None:
        return next((e for e in self.entries if e.service == service and e.key == key), None)
    def get_all(self, service: str) -> list[ConfigEntry]:
        return [e for e in self.entries if e.service == service]
    def set(self, service: str, key: str, value: str) -> None:
        entry = self.get(service, key)
        if entry is not None:
            entry.value = value
        else:
            self.entries.append(ConfigEntry(service=service, key=key, value=value))

def read_config(
    config_store: Annotated[ConfigStore, Depends("config_store")],
    service: str,
    key: str | None = None,
) -> str:
    """Reads configuration for a service. Returns a single key's value or all keys if no key specified.

    :param service: The name of the service to read configuration for.
    :param key: The specific configuration key to read. If not provided, returns all keys for the service.
    """
    if key is not None:
        entry = config_store.get(service, key)
        if entry is None:
            raise ValueError(f"Config not found: {service}/{key}")
        return f"{entry.key}={entry.value}"
    entries = config_store.get_all(service)
    if not entries:
        raise ValueError(f"No config found for service: {service}")
    return "\n".join(f"{e.key}={e.value}" for e in entries)

def modify_config(
    config_store: Annotated[ConfigStore, Depends("config_store")],
    service: str,
    key: str,
    value: str,
) -> str:
    """Modifies a configuration value for a service.

    :param service: The name of the service to modify configuration for.
    :param key: The configuration key to modify.
    :param value: The new value to set.
    """
    config_store.set(service, key, value)
    return f"Config updated: {service}/{key}={value}"
