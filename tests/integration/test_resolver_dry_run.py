"""Integration test: check-add tracks uv/pip dry-run in a throwaway venv."""

import subprocess
import sys
from pathlib import Path

import pytest

from pyconflict.application.use_cases.check_add_package import (
    CheckAddPackageRequest,
    CheckAddPackageUseCase,
)
from pyconflict.infrastructure.repositories.pypi_repository import PyPIPackageRepository
from pyconflict.infrastructure.resolver import ResolverDryRunService


@pytest.mark.integration
def test_check_add_matches_resolver_in_temp_venv(tmp_path: Path) -> None:
    venv_dir = tmp_path / "venv"
    subprocess.run([sys.executable, "-m", "venv", str(venv_dir)], check=True)
    python = venv_dir / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    subprocess.run(
        [str(python), "-m", "pip", "install", "-q", "pip"],
        check=True,
    )

    from pyconflict.infrastructure.repositories.disk_cache_repository import (
        DiskCacheRepository,
    )

    resolver = ResolverDryRunService(python_executable=str(python))
    cache = DiskCacheRepository(cache_dir=tmp_path / "cache", max_size_mb=5)
    use_case = CheckAddPackageUseCase(
        package_repo=PyPIPackageRepository(cache=cache),
        resolver_dry_run=resolver,
    )

    response = use_case.execute(CheckAddPackageRequest(package_name="idna"))
    assert response.safe_to_add is True
    assert response.resolver in {"uv", "pip"}
    assert len(response.plan.install) >= 1
