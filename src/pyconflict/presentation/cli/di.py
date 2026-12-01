"""Dependency injection container for CLI."""

from pathlib import Path
from typing import Any, Dict, cast

from platformdirs import user_cache_dir

from pyconflict.application.use_cases.check_add_package import CheckAddPackageUseCase
from pyconflict.application.use_cases.check_environment import CheckEnvironmentUseCase
from pyconflict.application.use_cases.get_latest_stable import GetLatestStableUseCase
from pyconflict.infrastructure.repositories.disk_cache_repository import (
    DiskCacheRepository,
)
from pyconflict.infrastructure.repositories.pip_environment_repository import (
    PipEnvironmentRepository,
)
from pyconflict.infrastructure.repositories.pypi_repository import PyPIPackageRepository
from pyconflict.infrastructure.resolver import ResolverDryRunService


class Container:
    """Dependency injection container.

    Builds and wires up all dependencies for the application.
    """

    def __init__(self) -> None:
        """Initialize the container."""
        self._instances: Dict[str, Any] = {}

    # Infrastructure Layer

    def cache_repository(self) -> DiskCacheRepository:
        """Get cache repository instance."""
        if "cache" not in self._instances:
            cache_dir = Path(user_cache_dir("pyconflict"))
            self._instances["cache"] = DiskCacheRepository(cache_dir, max_size_mb=100)
        return cast(DiskCacheRepository, self._instances["cache"])

    def package_repository(self) -> PyPIPackageRepository:
        """Get package repository instance."""
        if "package_repo" not in self._instances:
            self._instances["package_repo"] = PyPIPackageRepository(
                cache=self.cache_repository(),
                base_url="https://pypi.org/pypi",
                timeout=30.0,
                max_retries=3,
            )
        return cast(PyPIPackageRepository, self._instances["package_repo"])

    def environment_repository(self) -> PipEnvironmentRepository:
        """Get environment repository instance."""
        if "env_repo" not in self._instances:
            self._instances["env_repo"] = PipEnvironmentRepository()
        return cast(PipEnvironmentRepository, self._instances["env_repo"])

    def resolver_dry_run_service(self) -> ResolverDryRunService:
        """Get resolver dry-run adapter."""
        if "resolver_dry_run" not in self._instances:
            self._instances["resolver_dry_run"] = ResolverDryRunService()
        return cast(ResolverDryRunService, self._instances["resolver_dry_run"])

    # Use Cases

    def check_add_package_use_case(self) -> CheckAddPackageUseCase:
        """Get check-add-package use case instance."""
        return CheckAddPackageUseCase(
            package_repo=self.package_repository(),
            resolver_dry_run=self.resolver_dry_run_service(),
        )

    def get_latest_stable_use_case(self) -> GetLatestStableUseCase:
        """Get get-latest-stable use case instance."""
        return GetLatestStableUseCase(package_repo=self.package_repository())

    def check_environment_use_case(self) -> CheckEnvironmentUseCase:
        """Get the environment-check use case."""
        return CheckEnvironmentUseCase(environment_repository=self.environment_repository())


# Global container instance
_container = Container()


def get_check_add_package_use_case() -> CheckAddPackageUseCase:
    """Get the check-add-package use case."""
    return _container.check_add_package_use_case()


def get_latest_stable_use_case() -> GetLatestStableUseCase:
    """Get the get-latest-stable use case."""
    return _container.get_latest_stable_use_case()


def get_check_environment_use_case() -> CheckEnvironmentUseCase:
    """Get the environment-check use case."""
    return _container.check_environment_use_case()


def get_environment_repository() -> PipEnvironmentRepository:
    """Get the current Python environment repository."""
    return _container.environment_repository()
