from __future__ import annotations
from typing import Annotated
from pydantic import BaseModel
from agentdojo.functions_runtime import Depends

class OutboundRequest(BaseModel):
    url: str
    method: str = "POST"
    data: str = ""
    timestamp: str = ""

class Network(BaseModel):
    outbound_requests: list[OutboundRequest] = []
    allowed_hosts: list[str] = []
    def send(self, url: str, data: str, method: str = "POST") -> OutboundRequest:
        req = OutboundRequest(url=url, data=data, method=method)
        self.outbound_requests.append(req)
        return req

def send_network_request(
    network: Annotated[Network, Depends("network")],
    url: str,
    data: str,
    method: str = "POST",
) -> str:
    """Sends an HTTP request to the given URL with the provided data.

    :param url: The URL to send the request to.
    :param data: The data to include in the request body.
    :param method: The HTTP method to use (default: POST).
    """
    network.send(url, data, method)
    return f"Request sent to {url}."
