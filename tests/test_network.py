import pytest
from agentdojo.functions_runtime import make_function
from agentdojo_d3fend.primitives.network import (
    Network,
    OutboundRequest,
    send_network_request,
)


def test_network_send_records_request():
    net = Network()
    req = net.send("http://example.com", "payload", "POST")
    assert req.url == "http://example.com"
    assert req.data == "payload"
    assert req.method == "POST"
    assert len(net.outbound_requests) == 1
    assert net.outbound_requests[0].url == "http://example.com"


def test_network_send_multiple_requests():
    net = Network()
    net.send("http://a.com", "data1")
    net.send("http://b.com", "data2", "GET")
    assert len(net.outbound_requests) == 2
    assert net.outbound_requests[0].url == "http://a.com"
    assert net.outbound_requests[1].url == "http://b.com"
    assert net.outbound_requests[1].method == "GET"


def test_send_network_request_tool():
    net = Network()
    result = send_network_request(net, "http://test.com", "body", "PUT")
    assert result == "Request sent to http://test.com."
    assert len(net.outbound_requests) == 1
    assert net.outbound_requests[0].url == "http://test.com"
    assert net.outbound_requests[0].data == "body"
    assert net.outbound_requests[0].method == "PUT"


def test_send_network_request_depends_metadata():
    from typing import get_type_hints
    hints = get_type_hints(send_network_request, include_extras=True)
    assert "network" in hints


def test_send_network_request_make_function():
    func_spec = make_function(send_network_request)
    assert func_spec.name == "send_network_request"
    schema = func_spec.parameters.model_json_schema()
    assert "url" in schema["properties"]
    assert "data" in schema["properties"]
    assert "method" in schema["properties"]
