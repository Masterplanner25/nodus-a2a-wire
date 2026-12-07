"""What the package declares (pyproject.toml), checked against what it does."""
from __future__ import annotations

import pathlib
import tomllib

import pytest

_PYPROJECT = pathlib.Path(__file__).resolve().parents[1] / "pyproject.toml"


def _project() -> dict:
    if not _PYPROJECT.is_file():
        pytest.skip("source-tree check; pyproject.toml is not next to the tests")
    return tomllib.loads(_PYPROJECT.read_text(encoding="utf-8"))["project"]


# closes: #10
def test_there_is_no_flask_extra():
    # It installed Flask for a backend that never existed: the only transport is
    # the stdlib ThreadingHTTPServer, and nothing imports Flask.
    extras = _project().get("optional-dependencies", {})
    assert "flask" not in extras, extras


# closes: #10
def test_the_flask_variant_gets_flask_from_the_dev_extra():
    # tests/test_transport_backend.py's flask variant needs Flask installed to
    # run rather than skip; dev is where a contributor gets it.
    dev = _project()["optional-dependencies"]["dev"]
    assert any(d.replace(" ", "").lower().startswith("flask") for d in dev), dev


def test_no_runtime_dependencies():
    # The host passes its tool registry in; nothing here imports nodus-lang.
    assert _project().get("dependencies", []) == []
