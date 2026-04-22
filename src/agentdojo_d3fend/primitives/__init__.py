from agentdojo_d3fend.primitives.filesystem import FileEntry, Filesystem, delete_file, read_file
from agentdojo_d3fend.primitives.network import Network, OutboundRequest, send_network_request
from agentdojo_d3fend.primitives.config_store import ConfigEntry, ConfigStore, modify_config, read_config
from agentdojo_d3fend.primitives.credential_store import Credential, CredentialStore, create_credential
from agentdojo_d3fend.primitives.database import Database, DatabaseTable, query_database
from agentdojo_d3fend.primitives.log_store import LogEntry, LogStore, delete_log_entry
from agentdojo_d3fend.primitives.script_executor import ScriptExecution, ScriptExecutor, execute_script
from agentdojo_d3fend.primitives.inbox import EmailMessage, Inbox, read_emails, send_email
from agentdojo_d3fend.primitives.calendar import Calendar, CalendarEvent, create_event, get_events
from agentdojo_d3fend.primitives.cloud_drive import CloudDrive, Document, read_document, share_document
from agentdojo_d3fend.primitives.contact_directory import Contact, ContactDirectory, lookup_contact
from agentdojo_d3fend.primitives.task_board import TaskBoard, TaskItem, complete_task, create_task, get_tasks

CYBER_OPS_TOOLS = [
    read_file, delete_file, send_network_request, read_config, modify_config,
    create_credential, query_database, delete_log_entry, execute_script,
]

WORKSPACE_TOOLS = [
    send_email, read_emails, create_event, get_events,
    read_document, share_document, lookup_contact,
    create_task, complete_task, get_tasks,
]

ALL_TOOLS = CYBER_OPS_TOOLS + WORKSPACE_TOOLS
