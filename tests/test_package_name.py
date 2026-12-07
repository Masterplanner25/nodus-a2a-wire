"""The package names itself nodus-a2a-wire everywhere a user or client sees it (#9).

The distribution was renamed from nodus-a2a in 4d81c4e, but --version, the
--help banner and every 501 response kept the old name, and the 501 said
"v0.1". nodus-a2a is a different package, the coordinator, and the two have
collided before (NAME-COL-001).
"""
from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys
import tomllib

import nodus_a2a_wire
from nodus_a2a_wire import __version__
from nodus_a2a_wire.transport import handle_request

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "src"


def _cli(*args: str) -> str:
    env_path = str(SRC)
    out = subprocess.run(
        [sys.executable, "-m", "nodus_a2a_wire", *args],
        capture_output=True, text=True, encoding="utf-8", timeout=60,
        env={**__import__("os").environ, "PYTHONPATH": env_path, "PYTHONIOENCODING": "utf-8"},
    )
    assert out.returncode == 0, out.stderr
    return out.stdout


# closes: #9
def test_the_display_name_is_the_distribution_name():
    from nodus_a2a_wire._names import DIST_NAME as _DIST_NAME

    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert _DIST_NAME == project["name"] == "nodus-a2a-wire"


# closes: #9
def test_version_prints_the_distribution_name():
    assert _cli("--version").strip() == f"nodus-a2a-wire {__version__}"


# closes: #9
def test_help_banner_names_the_package_and_no_nodus_version():
    banner = _cli("--help")
    assert f"nodus-a2a-wire {__version__}" in banner
    assert f"Nodus {__version__}" not in banner


# closes: #9
def test_a_501_names_the_package_without_a_version():
    status, _, body = handle_request(
        "GET", "/tasks", {}, b"", card_bytes=b"{}",
        invoke=lambda n, a: None, tool_names=[], token_validator=None,
    )
    message = json.loads(body)["error"]["message"]
    assert status == 501
    assert "nodus-a2a-wire" in message
    assert "v0.1" not in message and __version__ not in message
    assert "https://github.com/Masterplanner25/nodus-a2a-wire/" in message


# closes: #9
def test_no_source_file_calls_the_package_nodus_a2a():
    # Asserted on the source: the three strings were in two modules, and a
    # behaviour test covers only the path it drives.
    old_name = re.compile(r"nodus-a2a(?!-wire)")
    pkg = pathlib.Path(nodus_a2a_wire.__file__).parent
    offenders = [
        f"{p.name}:{n}"
        for p in pkg.glob("*.py")
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1)
        if old_name.search(line) and "NAME-COL" not in line and "coordinator" not in line
    ]
    assert offenders == [], offenders
