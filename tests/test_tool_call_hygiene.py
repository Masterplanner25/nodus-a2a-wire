"""Tool-call shape and tool-error hygiene (#4, #5).

#4: a tool call whose `args` was not an object ran the tool with `{}`, and the
caller got a success. #5: a raising tool's `str(exc)` went to the caller
verbatim, paths, hosts and credentials included. Both are driven through
`handle_request`, the function the HTTP server calls.
"""

from __future__ import annotations

import json
import logging

import pytest

from nodus_a2a_wire import ServerConfig, ToolError
from nodus_a2a_wire.transport import handle_request

SECRET = "DB error connecting to 10.0.1.5:5432 using s3cr3t at /srv/app/db.py line 42"


def _call(invoke, data, **kwargs):
    body = json.dumps({
        "message": {"messageId": "m1", "role": "ROLE_USER", "parts": [{"data": data}]},
    }).encode("utf-8")
    status, _, raw = handle_request(
        "POST", "/message:send", {"A2A-Version": "1.0"}, body,
        card_bytes=b"{}", invoke=invoke, tool_names=["app.tool"],
        token_validator=None, **kwargs,
    )
    return status, json.loads(raw)["message"]["parts"][0]["data"]


class _Recorder:
    def __init__(self, raises=None):
        self.calls = []
        self.raises = raises

    def __call__(self, name, args):
        self.calls.append((name, args))
        if self.raises is not None:
            raise self.raises
        return {"ok": True}


# closes: #4
@pytest.mark.parametrize("bad", [[1, 2, 3], "x", 5, None])
def test_non_object_args_are_refused_and_the_tool_does_not_run(bad):
    invoke = _Recorder()
    status, data = _call(invoke, {"tool": "app.tool", "args": bad})
    assert status == 200  # the A2A message is fine; the tool call is not
    assert data["type"] == "InvalidToolCallError"
    assert "must be a JSON object" in data["error"]
    assert invoke.calls == []


def test_object_args_reach_the_tool():
    invoke = _Recorder()
    _call(invoke, {"tool": "app.tool", "args": {"n": 1}})
    assert invoke.calls == [("app.tool", {"n": 1})]


# closes: #5
def test_a_raising_tools_message_stays_on_the_server(caplog):
    invoke = _Recorder(raises=RuntimeError(SECRET))
    with caplog.at_level(logging.ERROR, logger="nodus_a2a_wire.handler"):
        status, data = _call(invoke, {"tool": "app.tool"})
    assert status == 200
    sent = json.dumps(data)
    for fragment in ("10.0.1.5", "s3cr3t", "/srv/app", "RuntimeError"):
        assert fragment not in sent
    assert data["type"] == "ToolFailed"
    assert data["error"] == f"Tool 'app.tool' failed. Error id: {data['error_id']}."
    # The operator can find it: the log has the id and the real cause.
    logged = "\n".join(r.getMessage() for r in caplog.records)
    assert data["error_id"] in logged and SECRET in logged


def test_each_failure_gets_its_own_error_id():
    invoke = _Recorder(raises=RuntimeError("x"))
    ids = {_call(invoke, {"tool": "app.tool"})[1]["error_id"] for _ in range(3)}
    assert len(ids) == 3


# closes: #5
def test_a_tool_error_is_meant_for_the_caller_and_is_sent():
    invoke = _Recorder(raises=ToolError("no such customer: 42"))
    _, data = _call(invoke, {"tool": "app.tool"})
    assert data == {"error": "no such customer: 42", "type": "ToolError"}


# closes: #5
def test_expose_tool_errors_restores_the_verbatim_message():
    invoke = _Recorder(raises=RuntimeError(SECRET))
    _, data = _call(invoke, {"tool": "app.tool"}, expose_tool_errors=True)
    assert data == {"error": SECRET, "type": "RuntimeError"}


def test_the_server_config_defaults_to_withholding():
    config = ServerConfig(base_url="https://e.x", agent_name="a", agent_description="d")
    assert config.expose_tool_errors is False


# closes: #5
@pytest.mark.parametrize("expose", [False, True])
def test_the_servers_setting_reaches_the_handler_over_http(expose):
    """`ServerConfig.expose_tool_errors` is read by the running server, not only by tests."""
    import time
    import urllib.request

    from nodus_a2a_wire import A2AHttpServer

    config = ServerConfig(base_url="https://e.x", agent_name="a", agent_description="d",
                          host="127.0.0.1", port=0, expose_tool_errors=expose)
    server = A2AHttpServer(config=config, invoke=_Recorder(raises=RuntimeError(SECRET)),
                           tool_names=["app.tool"], tools=[])
    server.serve_in_thread()
    try:
        for _ in range(100):
            if server.port != 0:
                break
            time.sleep(0.02)
        body = json.dumps({"message": {"messageId": "m1", "role": "ROLE_USER",
                                       "parts": [{"data": {"tool": "app.tool"}}]}}).encode()
        req = urllib.request.Request(
            f"http://127.0.0.1:{server.port}/message:send", data=body, method="POST",
            headers={"Content-Type": "application/a2a+json", "A2A-Version": "1.0"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read())["message"]["parts"][0]["data"]
    finally:
        server.close()
    assert (SECRET in data["error"]) is expose
