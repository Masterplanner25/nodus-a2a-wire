# nodus-a2a-wire — Claude instructions

## What this is, and where it sits

An **A2A 1.0.0 wire-protocol adapter**: an HTTP+JSON server (`A2AHttpServer`) that
serves a Nodus host's tools as A2A agent skills, with Agent Card discovery, bearer
auth and `A2A-Version` negotiation. Message-only: it never creates A2A Tasks.
Published to **PyPI** as `nodus-a2a-wire`, module `nodus_a2a_wire`, src layout.

**This checkout is `C:\dev\a2a-wire-pub`, and the GitHub repo is
`Masterplanner25/nodus-a2a-wire`.** The directory name differs from the package.
It moved here from `C:\codev\a2a-wire-pub` on 2026-09-25.

How it relates to Nodus (the language lives at `C:\dev\Coding Language`, repo
`Masterplanner25/Nodus`):

- **No runtime dependency on `nodus-lang`.** A host constructs `A2AHttpServer` in
  Python and wires it to its own `NodusRuntime.tool_registry`, so the runtime arrives
  by injection. `nodus-lang` is a `dev` extra, for one test.
- It is nevertheless a **registered dependent** (`tools/nodus_lang_dependents.json`
  in the language repo): nodus-lang's Gate 10a runs this suite, because
  `tests/test_invariants.py::test_no_new_opcodes` imports `nodus.vm.vm` and a
  nodus-lang change can turn it red. The registry calls it "a canary, not a
  component". Do not argue it out of the registry on the grounds that its runtime
  dependencies are empty.
- It is **not `nodus-a2a`**. That is the AgentCoordinator, `C:\dev\nodus-a2a`. This
  code began in that repo and was split out (#477 in the language repo); the shared
  history ends at `10746ce`. The story is in the language repo,
  `docs/ecosystem/COMPANION_REPOS.md` § nodus-a2a.

## Running and testing

```powershell
cd C:\dev\a2a-wire-pub
PYTHONPATH="C:/dev/Coding Language/src" "C:/dev/Coding Language/.venv/Scripts/python.exe" -m pytest -q
& "C:/dev/Coding Language/.venv/Scripts/python.exe" -m ruff check .
```

`pyproject.toml` sets `pythonpath = ["src"]`, so the package needs no install; it is
**not** installed in the language repo's `.venv`. The `PYTHONPATH` prefix points the
opcode test at the nodus-lang working tree, which is what Gate 10a does. Without
nodus-lang that test skips. **There is one transport backend, the stdlib
`ThreadingHTTPServer`.** `tests/test_transport_backend.py`'s flask variant checks
that installing Flask changes nothing on the wire; it skips without Flask (the
`.venv` has it). Flask is in the `dev` extra for that test only. A `[flask]` extra
installed it for a backend that never existed until #10 removed it; do not
reintroduce one.

`tests/test_integration.py` starts real servers on loopback ports. If a test fails
in a way that looks like a port conflict, check that no other suite is running.

**CI** (`.github/workflows/ci.yml`, one job named `test`) runs on every push and PR:
ruff 0.17.6 (rule set stated in `pyproject.toml`), mypy, pytest on 3.11, 3.12 and 3.13
with nodus-lang and Flask (both via `dev`) installed so nothing skips, a build plus
`twine check` (twine 7+), and a smoke test of the installed wheel: no `nodus_a2a` module,
no `nodus` needed, `__version__` equal to the metadata, and a server on port 0 serving
its Agent Card. `test` is the required status check on `main`; rename the job and the
protection rule must change with it.

## Rules

- **The module must stay `nodus_a2a_wire`.** It used to be `nodus_a2a`, the same
  module the published coordinator ships: installing one over the other deleted the
  other's classes with pip reporting success (NAME-COL-001). Renaming the distribution
  did not fix it; renaming the module did.
- **Do not add `nodus-lang` to `dependencies`.** Nothing here imports it. It used to be
  declared with a `<5.0.0` cap, which both violated the no-caps policy and was not a
  real dependency (CHANGELOG 0.1.0).
- **The opcode test asserts this package adds no opcodes, not nodus-lang's
  `BYTECODE_VERSION`.** It used to pin `== 4`, a number this package cannot change,
  and nodus-lang 5.17.0 turned it red (PR #2). Do not reintroduce a check on
  nodus-lang's own numbers.
- **The standing assertions** in `tests/test_invariants.py` (no Task emitted, no
  `kind` discriminator, no legacy `agent.json`, capability honesty, …) are the
  design's contract (`docs/design/00-decisions.md`). Keep them green.
- **No `token_validator` means dev mode: every request is accepted.** README and
  `docs/governance/TECH_DEBT.md` (TD-A2A-003) both say so. Do not weaken that warning.
- **A tool's exception text does not reach the caller by default** (#5). Only a
  `ToolError`'s message is sent as written, or every message when
  `ServerConfig.expose_tool_errors` is set; otherwise the caller gets a generic message
  and an error id, and the exception is logged under that id. Do not add a path that
  puts `str(exc)` of an arbitrary exception into a response.
- **A present `args` must be a JSON object** (#4); anything else is
  `InvalidToolCallError` and the tool does not run. It used to become `{}` silently.
- Issues #4 and #5 began on the `nodus-a2a` repo (filed before the split) and were
  transferred here on 2026-12-05.
- **The package ships `py.typed`**: keep mypy clean, since consumers' type checkers read
  these annotations.
- `twine` 6.2.0 rejects hatchling's `Metadata-Version: 2.5` as invalid. Use 7.0.0 or
  later; the package is fine, the validator is stale.

## Version: two places

`pyproject.toml` (`version =`) and `src/nodus_a2a_wire/__init__.py` (`__version__`).
CI's wheel smoke test compares them, so a missed one fails `test`.

**Every string that names this package comes from `_names.DIST_NAME`** (#9):
`--version`, the `--help` and `serve` banners, the server thread's name, and the 501
message. Through 0.2.0 they said `nodus-a2a`, the coordinator's name.
`tests/test_package_name.py` fails if a source file says `nodus-a2a` without `-wire`.
The 501 message carries no version on purpose: it goes to any client.

The other `"0.1.0"` literals (`ServerConfig.agent_version` in `config.py`, the
`--agent-version` default in `__main__.py`) are the default version of the *served
agent* advertised in its Agent Card, not this package's version.

## Release

1. `CHANGELOG.md` `[Unreleased]` → `[X.Y.Z] — date`; bump both version places.
2. Run the suite. PR to `main` and merge it.
3. From a clean tree (a `git worktree add --detach` of the merge commit), clear `dist/`, then
   `python -m build` → `python -m twine check dist/*` (twine 7.0.0+).
4. `python -m twine upload dist/nodus_a2a_wire-X.Y.Z*` (account-scoped token in
   `~/.pypirc`). **Never write a token into any file in any repo.**
5. Tag `vX.Y.Z` and create the GitHub release **only after** the upload succeeds.
6. `pip install nodus-a2a-wire==X.Y.Z` in a fresh venv to confirm. PyPI's JSON API and
   simple index lag for minutes after an upload; that is not a failed upload.

## Repo mechanics

- **Default branch is `main`**, protected: a PR, the `test` check passing on an
  up-to-date branch, admins included; no force-push or deletion. Branches delete on
  merge. Branch, PR, the user merges.
- Commit with the `Co-Authored-By: Claude <model you are running> <noreply@anthropic.com>`
  trailer.
- A commit or PR body with `fix`/`close`/`resolve` before `#N` closes issue N on merge,
  even after "not". Only use them for issues the change resolves.
- `CHANGELOG.md` entries go in `[Unreleased]` in the same PR as the change.
- `Session Handoff Summary.md` at the root is gitignored: local notes on where work
  stopped, never committed.
- `docs/governance/TECH_DEBT.md` is a working document, not settled policy (it was
  reviewed against the code at 0.2.0).
