"""Unit tests for resolver dry-run parsing and command wiring."""

import json
from unittest.mock import MagicMock, patch

from pyconflict.infrastructure.resolver.dry_run import (
    ResolverDryRunService,
    _parse_pip_report,
    _parse_uv_output,
)

UV_SUCCESS = """\
Using Python 3.11.0 environment at: .venv
Resolved 2 packages in 10ms
Would install 2 packages
 + requests==2.31.0
 + urllib3==2.0.0
"""

UV_CONFLICT = """\
Using Python 3.11.0 environment at: .venv
  × No solution found when resolving dependencies:
  ╰─▶ Because pyopenssl==23.0.0 depends on cryptography>=38.0.0,<40
"""

PIP_REPORT = {
    "version": "1",
    "install": [
        {"metadata": {"name": "requests", "version": "2.31.0"}},
        {"metadata": {"name": "urllib3", "version": "2.0.0"}},
    ],
}


def test_parse_uv_output_installs():
    plan = _parse_uv_output(UV_SUCCESS)
    assert len(plan.install) == 2
    assert plan.install[0].name == "requests"
    assert plan.install[0].action == "install"
    assert plan.uninstall == []


def test_parse_uv_output_uninstall():
    text = UV_SUCCESS + "\n - urllib3==1.26.0\n + urllib3==2.0.0\n"
    plan = _parse_uv_output(text)
    assert len(plan.uninstall) == 1
    assert plan.uninstall[0].action == "uninstall"


def test_parse_pip_report():
    plan = _parse_pip_report(json.dumps(PIP_REPORT), return_code=0)
    assert len(plan.install) == 2
    assert plan.install[0].name == "requests"


@patch("pyconflict.infrastructure.resolver.dry_run.shutil.which", return_value="uv")
@patch("pyconflict.infrastructure.resolver.dry_run.subprocess.run")
def test_uv_command_success(mock_run: MagicMock, _which: MagicMock) -> None:
    mock_run.return_value = MagicMock(returncode=0, stdout=UV_SUCCESS, stderr="")
    service = ResolverDryRunService(python_executable="/usr/bin/python3")
    result = service.dry_run_install("requests")
    assert result.success is True
    assert result.resolver == "uv"
    assert len(result.plan.install) == 2
    args = mock_run.call_args[0][0]
    assert args[0] == "uv"
    assert "--dry-run" in args


@patch("pyconflict.infrastructure.resolver.dry_run.shutil.which", return_value="uv")
@patch("pyconflict.infrastructure.resolver.dry_run.subprocess.run")
def test_uv_command_resolution_failure(mock_run: MagicMock, _which: MagicMock) -> None:
    mock_run.return_value = MagicMock(returncode=1, stdout=UV_CONFLICT, stderr="")
    service = ResolverDryRunService(python_executable="/usr/bin/python3")
    result = service.dry_run_install("pyopenssl==23.0.0")
    assert result.success is False


@patch("pyconflict.infrastructure.resolver.dry_run.shutil.which", return_value=None)
@patch("pyconflict.infrastructure.resolver.dry_run.subprocess.run")
def test_pip_fallback_when_uv_missing(mock_run: MagicMock, _which: MagicMock) -> None:
    mock_run.return_value = MagicMock(returncode=0, stdout=json.dumps(PIP_REPORT), stderr="")
    service = ResolverDryRunService(python_executable="/usr/bin/python3")
    result = service.dry_run_install("requests")
    assert result.resolver == "pip"
    assert result.success is True
    command = mock_run.call_args[0][0]
    assert command[1:4] == ["-m", "pip", "install"]
