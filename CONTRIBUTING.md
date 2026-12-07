# Contributing to nodus-a2a-wire

## Setup

```bash
git clone https://github.com/Masterplanner25/nodus-a2a-wire.git
cd nodus-a2a-wire
pip install -e ".[dev]"
```

`dev` brings pytest, nodus-lang and Flask. The package itself has no runtime dependencies and
never imports nodus-lang: a host passes its own tool registry in. nodus-lang is there
for one test, `tests/test_invariants.py::test_no_new_opcodes`, which checks this package
adds no opcodes to the Nodus VM; it skips without nodus-lang. Flask is there for the
flask variant in `tests/test_transport_backend.py`, which checks that installing Flask
changes nothing on the wire; it skips without Flask.

## Running tests

```bash
pytest -q -rs     # -rs lists any skip; with the setup above there are none
```

`tests/test_integration.py` starts real servers on loopback ports. A failure that looks
like a port conflict usually means another suite is running at the same time.

## Lint and types

```bash
pip install ruff==0.17.6 mypy
ruff check .                                       # rule set stated in pyproject.toml
mypy src/nodus_a2a_wire --ignore-missing-imports   # the package ships py.typed
```

## Rules worth knowing first

- The module is `nodus_a2a_wire`. Never ship a module named `nodus_a2a`: that is
  nodus-a2a's module, and installing one over the other deleted classes with pip
  reporting success.
- The server is message-only: it never creates an A2A Task. The standing assertions in
  `tests/test_invariants.py` are the design's contract (`docs/design/00-decisions.md`).
- A tool's exception text does not reach the caller unless it is a `ToolError` or
  `ServerConfig.expose_tool_errors` is set. Do not add a path that sends `str(exc)`.
- The version is written in two places, `pyproject.toml` and
  `src/nodus_a2a_wire/__init__.py`; CI fails if they differ.

## Submitting changes

`main` is protected: every change, the maintainer's included, goes through a pull
request, and nothing merges until the `test` check passes on a branch up to date with
`main`.

1. Create a branch from `main` (or from a fork).
2. Add tests for any new behaviour.
3. Add an entry under `[Unreleased]` in `CHANGELOG.md` in the same pull request, for
   any change a user could notice. Reference the issue number.
4. Run the tests with no skips, plus ruff and mypy.
5. Open a pull request saying what changes and why. CI (`.github/workflows/ci.yml`)
   runs ruff, mypy, the tests on Python 3.11, 3.12 and 3.13, a build with
   `twine check`, and a smoke test of the installed wheel.

## Security

Report vulnerabilities privately; see [SECURITY.md](SECURITY.md).
