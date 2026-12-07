# Changelog

All notable changes to nodus-a2a-wire are documented here.

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versioning: [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

---

## [0.3.0] — 2026-12-06

**A minor, because two changes reach existing users.** Every 501 response carries new
text, naming `nodus-a2a-wire` instead of "nodus-a2a v0.1" (#9); its error code and
status are unchanged. The `[flask]` extra is gone, so `pip install
nodus-a2a-wire[flask]` warns instead of installing Flask, which nothing used (#10).
Also: `--version` and the CLI banners name the package correctly (#9), `py.typed`,
SPDX packaging metadata, `SECURITY.md` and `CONTRIBUTING.md`, two type fixes with no
behaviour change, and CI.

### Added

- **`py.typed`.** The package's annotations are now read by type checkers in projects
  that use it. mypy is clean on the package and runs in CI.
- **`SECURITY.md` and `CONTRIBUTING.md`.** The repo had neither.

### Changed

- **Packaging metadata.** The license is an SPDX expression (`MIT`) with the license
  file listed, replacing the `License ::` classifier; keywords, `Typing :: Typed` and
  an Issues link are added.

### Removed

- **#10: the `[flask]` extra.** It installed Flask for an "alternative transport
  backend" that never existed: the server is the stdlib `ThreadingHTTPServer` and
  nothing imports Flask. `pip install nodus-a2a-wire[flask]` now warns that the extra
  does not exist and installs the package without Flask, which it never used. Flask
  moves to the `dev` extra, for the test that checks installing it changes nothing.

### Fixed

- **#9: `--version`, the `--help` banner and the 501 message name `nodus-a2a-wire`.**
  They said `nodus-a2a`, the old name and a different package (the coordinator); the
  banner called this package's version a Nodus version; and every 501 told A2A
  clients the operation was unsupported "in nodus-a2a v0.1". The name is now defined
  once, in `_names.py`, and used in those three and in two more places the issue did
  not list (the `serve` startup banner and the server thread's name), found by a test
  that scans the source for the old name. The 501 message now carries no version, and links the
  deferred-features inventory by URL, since `docs/` is not in the wheel. A client
  that matched the old 501 text sees new text; the error code and status are
  unchanged.
- **Two type errors in `transport.py`**, found when CI added mypy: a re-declared
  `resp_headers`, and `A2AHttpServer.host` typed as possibly bytes. No behaviour
  change.

---

## [0.2.0] — 2026-12-05

**Two behaviour changes, which is why this is a minor.** A raising tool's
exception text no longer reaches the caller by default, and a tool call with
non-object `args` is refused instead of run with `{}`.

### Fixed

- **#4: Non-object `args` were replaced by `{}` and the tool ran.** A call such
  as `{"tool": "t", "args": [1, 2, 3]}` invoked the tool with no arguments and
  answered with success. A present `args` must now be a JSON object; anything
  else gets an error DataPart with `"type": "InvalidToolCallError"` and the
  tool does not run. An absent `args` still means none.
- **#5: A raising tool's `str(exc)` was sent to the caller verbatim**, so a
  message carrying a path, host or credential left the server. By default the
  caller now gets `"Tool '<name>' failed. Error id: <id>."` with
  `"type": "ToolFailed"` and `"error_id"`, and the exception and traceback are
  logged at ERROR on `nodus_a2a_wire.handler` under that id.

### Added

- `ToolError`: raise it from a tool when its message is meant for the caller;
  it is sent as written.
- `ServerConfig.expose_tool_errors` (default `False`): send every exception's
  text verbatim, the 0.1.0 behaviour.
- `InvalidToolCallError`, exported.

---

## [0.1.0] — 2026-08-26

First publish. The package existed and was complete since 2026-05-29 but **could
not be published**: it declared the distribution name `nodus-a2a`, which is taken
by a different first-party package.

### Changed

- **Distribution renamed `nodus-a2a` -> `nodus-a2a-wire`**, matching the repo.

- **Python module renamed `nodus_a2a` -> `nodus_a2a_wire`.** Renaming the
  distribution alone was not enough: the published `nodus-a2a` coordinator ships
  a module *also* called `nodus_a2a`, so installing both wrote one over the
  other. Measured before the fix — installing this package on top of the
  published coordinator left `AgentCoordinator`, `AgentRegistry` and
  `DeadLetterService` gone, with pip reporting success. Both now coexist.

- **`nodus-lang` removed from `dependencies`.** Nothing here imports it: a host
  constructs `A2AHttpServer` and wires it to their own
  `NodusRuntime.tool_registry`, so the runtime arrives by injection. Verified by
  installing with `--no-deps` into a clean venv and importing the full API with
  nodus-lang absent. It is now a `dev` extra, for the one test that needs it.

  The declaration had also pinned `nodus-lang>=4.0.0,<5.0.0`, which would have
  excluded every 5.x release and violated the no-caps policy. The suite passes
  188/188 against nodus-lang 5.5.0.

- **Project URLs** now point at `Masterplanner25/nodus-a2a-wire` rather than the
  coordinator's repo.

See [nodus-lang#477](https://github.com/Masterplanner25/Nodus/issues/477).

---

## [0.1.0-unpublished] — 2026-05-29

Initial release — prepare-not-publish (coordinated three-artifact launch with
nodus-lang 4.0.0 and nodus-mcp 0.1.0).

### Added

- **A2A 1.0.0 message-only server** over HTTP+JSON/REST (`A2AHttpServer`).
- **std:tool → AgentSkill projection** (`project_skill`, `build_agent_card`):
  tool name, description, tags, and metadata examples projected to AgentSkill;
  deprecated tools excluded.
- **Agent Card serving** at `/.well-known/agent-card.json` (1.0 well-known URI;
  `agent.json` 0.3-era path returns 404).
- **Part type dispatch**: tool results automatically dispatched to the correct
  A2A Part variant — `str` → TextPart, `bytes` → RawPart (base64), all other
  JSON-serializable values → DataPart.
- **Tool-call-envelope dispatch** via `DataPart(data={"tool": "<name>",
  "args": {...}})` with single-tool fallback for single-tool agents.
- **Bearer auth** (`HTTPAuthSecurityScheme`) — token validator callable in
  `ServerConfig`; dev mode allows all requests when validator is not set.
- **A2A-Version negotiation** — lenient on missing header, strict on mismatch
  (`VersionNotSupportedError` → HTTP 400); matches Major.Minor, accepts patch.
- **Error packaging** — tool exceptions are returned as an error DataPart in an
  HTTP 200 response (application errors never become HTTP 5xx).
- **snake_case ↔ camelCase codec** throughout (`mediaType`, `messageId`,
  `contextId`, `protocolBinding`, etc.); proto field names never leak to wire.
- **8 standing assertions** (`test_invariants.py`) covering no-new-opcodes,
  no-task-emitted, no-kind-discriminator, no-legacy-wellknown, version-
  negotiation, codec-name-mapping, capability-honesty, and inversion-note.
- **169 tests** (unit, transport, integration) with 93% source coverage.
- **CLI entry-point** (`python -m nodus_a2a_wire serve`) for smoke-testing
  connectivity and Agent Card serving.

### Design decisions

- **D5 (message-only archetype)**: server never emits a Task in v0.1. All
  task-management operations return `UnsupportedOperationError` (HTTP 501).
- **D6 (inversion note)**: A2A `INPUT_REQUIRED` is the park-and-resume model.
  The nodus-mcp no-thread-parks rule must NOT be imported into a2a v0.2 Task
  lifecycle. This is documented in `docs/design/05-deferred-features.md §2`.
- **BYTECODE_VERSION**: stays 4. Zero new nodus-lang opcodes introduced.

### Deferred to v0.2+

Task lifecycle, streaming (`SendStreamingMessage`), push notifications, Agent
Card signing (D8a), extended/authenticated card (D8b), JSON-RPC binding,
gRPC, OAuth2/OIDC/mTLS, tenant routing, 0.3 wire-dialect compatibility.
See `docs/design/05-deferred-features.md` for the full inventory.

[0.3.0]: https://github.com/Masterplanner25/nodus-a2a-wire/releases/tag/v0.3.0
[0.2.0]: https://github.com/Masterplanner25/nodus-a2a-wire/releases/tag/v0.2.0
[0.1.0]: https://github.com/Masterplanner25/nodus-a2a-wire/releases/tag/v0.1.0
