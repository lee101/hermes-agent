"""In-process checks for the optional dashboard route-prefix kernel."""

from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from starlette._utils import get_route_path as reference
from starlette.testclient import TestClient

from hermes_cli import jojo_starlette as routes
from hermes_cli import web_server_dashboard as dashboard
from hermes_cli import web_session_sockets as sockets
from tests.hermes_cli import test_plugin_secondary_profile_host as secondary
from tests.hermes_cli.conftest_plugin_ws_tickets import (
    _PLUGIN_PROTO, _mint_plugin, _origin, _plugin_protocols, plugin_webapp_context,
)

daemon = secondary.daemon


@pytest.fixture
def observed(monkeypatch):
    """Observe the actual binary when installed, or Starlette when absent."""
    kernel = routes._kernel()
    calls = []
    if kernel is None:
        if Path(routes.__file__).with_name("route_v1.so").is_file():
            pytest.fail("installed plugin route library did not load with the pinned Starlette version")

        def fallback(scope):
            calls.append(scope.get("root_path", ""))
            return reference(scope)

        monkeypatch.setattr(routes, "_fallback", fallback)
    else:
        def trace(data, n, mount, size):
            calls.append(mount.decode())
            return kernel(data, n, mount, size)

        monkeypatch.setattr(routes, "_kernel", lambda: trace)
        monkeypatch.setattr(routes, "_fallback", lambda _: pytest.fail("unexpected Python route fallback"))
    return calls


def test_plugin_name_and_socket_state_match_starlette(observed):
    principal = {"user": "fixture"}
    state = SimpleNamespace(**{sockets.GATE_PRINCIPAL: principal})
    for root in ("", "/", "/mount", "/mount/", "/雪🚀", "/a\0b", "/é", "/e\u0301"):
        for prefix in (root, root + "x", "/else", "/e\u0301", "/é"):
            for tail in ("", "/", "/api/plugins/probe/events", "//api/plugins/probe", "/api/plugins/"):
                scope = {"path": prefix + tail, "root_path": root}
                path = reference(scope)
                plugin = path.startswith("/api/plugins/")
                assert routes.get_route_path(scope) == path
                assert dashboard._plugin_api_name(scope) == (path.split("/")[3] if plugin else "")
                ws = SimpleNamespace(scope=scope, state=state)
                assert sockets.gate_admitted_plugin_ws(ws) == (principal if plugin else None)
    assert "/雪🚀" in observed
    assert routes.get_route_path({"path": "/probe"}) == "/probe"


def test_prefixed_secondary_http_request(daemon, observed):
    secondary._beta_plugin(daemon)
    root = "/hermes"
    client = TestClient(daemon.client.app, root_path=root)
    response = client.get(root + secondary.PING, headers=daemon.beta_ticket())
    assert (response.status_code, response.json()) == (200, {"hosted": True})
    (call,) = daemon.calls
    assert (call.home, call.path) == (daemon.beta, "/ping")
    assert observed.count(root) >= 2  # runtime gate and plugin host forwarding


def test_prefixed_ticket_socket(tmp_path, monkeypatch, observed):
    from hermes_cli import web_server

    with plugin_webapp_context(tmp_path, monkeypatch) as env:
        ticket = _mint_plugin(env.client, "probe")
        root = "/hermes"
        client = TestClient(web_server.app, base_url="http://localhost", root_path=root)
        with client.websocket_connect(
            "ws://localhost/hermes/api/plugins/probe/events",
            headers=_origin(), subprotocols=_plugin_protocols(ticket),
        ) as ws:
            assert ws.accepted_subprotocol == _PLUGIN_PROTO
            assert ws.receive_json()["home"] == str(env.launch)
            ws.send_text("bye")
        assert observed.count(root) >= 2


def test_unsupported_inputs_and_bad_offset_use_starlette():
    with patch.object(routes, "_kernel", return_value=lambda *_: -1), patch.object(
        routes, "_fallback", wraps=reference
    ) as fallback:
        for path in ("/mount/ok", "/mount/\udcff", "/" * 65537):
            scope = {"path": path, "root_path": "/mount"}
            assert routes.get_route_path(scope) == reference(scope)
        assert fallback.call_count == 3
