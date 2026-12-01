"""Run ``uv pip install --dry-run`` or ``pip install --dry-run --report``."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from typing import List, Optional, Sequence

from pyconflict.application.exceptions import RepositoryError
from pyconflict.domain.entities import DryRunInstallResult, InstallPlan, PlanChange
from pyconflict.domain.repositories import IResolverDryRunPort

_UV_CHANGE_RE = re.compile(r"^\s*([+-])\s+([^=]+)==([^\s]+)\s*$", re.MULTILINE)


class ResolverDryRunService(IResolverDryRunPort):
    """Adapter that delegates install simulation to ``uv`` or ``pip``."""

    def __init__(
        self, python_executable: Optional[str] = None, timeout_seconds: float = 180.0
    ) -> None:
        self._python = python_executable or sys.executable
        self._timeout = timeout_seconds

    def dry_run_install(self, requirement: str) -> DryRunInstallResult:
        if shutil.which("uv"):
            return self._run_uv(requirement)
        return self._run_pip(requirement)

    def _run_uv(self, requirement: str) -> DryRunInstallResult:
        command = [
            "uv",
            "pip",
            "install",
            "--python",
            self._python,
            "--dry-run",
            requirement,
        ]
        return self._execute(command, resolver="uv", requirement=requirement)

    def _run_pip(self, requirement: str) -> DryRunInstallResult:
        command = [
            self._python,
            "-m",
            "pip",
            "install",
            "--dry-run",
            "-q",
            "--report",
            "-",
            requirement,
        ]
        return self._execute(command, resolver="pip", requirement=requirement)

    def _execute(
        self, command: Sequence[str], resolver: str, requirement: str
    ) -> DryRunInstallResult:
        env = {
            "PIP_DISABLE_PIP_VERSION_CHECK": "1",
            "PIP_NO_INPUT": "1",
        }
        try:
            completed = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=self._timeout,
                env={**os.environ, **env},
            )
        except subprocess.TimeoutExpired as exc:
            raise RepositoryError(f"Resolver timed out after {self._timeout}s") from exc
        except OSError as exc:
            raise RepositoryError(f"Could not run resolver: {exc}") from exc

        stdout = completed.stdout or ""
        stderr = completed.stderr or ""
        combined = f"{stdout}\n{stderr}".strip()
        message = stderr.strip() or stdout.strip()

        if resolver == "pip":
            plan = _parse_pip_report(stdout, completed.returncode)
        else:
            plan = _parse_uv_output(combined)

        success = completed.returncode == 0 and not _uv_resolution_failed(combined)
        if not success and not message:
            message = f"Resolution failed for {requirement}"

        return DryRunInstallResult(
            success=success,
            resolver=resolver,
            message=message,
            plan=plan,
        )


def _uv_resolution_failed(output: str) -> bool:
    return "no solution found" in output.lower()


def _parse_uv_output(output: str) -> InstallPlan:
    installs: List[PlanChange] = []
    uninstalls: List[PlanChange] = []
    for sign, name, version in _UV_CHANGE_RE.findall(output):
        change = PlanChange(name=name.strip(), version=version.strip(), action="")
        if sign == "+":
            change = PlanChange(name=change.name, version=change.version, action="install")
            installs.append(change)
        else:
            change = PlanChange(name=change.name, version=change.version, action="uninstall")
            uninstalls.append(change)
    return InstallPlan(install=installs, uninstall=uninstalls)


def _parse_pip_report(stdout: str, return_code: int) -> InstallPlan:
    if return_code != 0:
        return InstallPlan()
    json_text = _extract_json_object(stdout)
    if not json_text:
        return InstallPlan()
    try:
        data = json.loads(json_text)
    except json.JSONDecodeError:
        return InstallPlan()
    installs: List[PlanChange] = []
    for item in data.get("install", []):
        metadata = item.get("metadata") or {}
        name = metadata.get("name")
        version = metadata.get("version")
        if name and version:
            installs.append(PlanChange(name=name, version=str(version), action="install"))
    return InstallPlan(install=installs, uninstall=[])


def _extract_json_object(text: str) -> str:
    start = text.find("{")
    if start < 0:
        return ""
    depth = 0
    for index in range(start, len(text)):
        char = text[index]
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return text[start : index + 1]
    return ""
