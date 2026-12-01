"""Use case for checking if a package can be added safely."""

from dataclasses import dataclass, field
from typing import List, Optional

from pyconflict.application.exceptions import PackageNotFoundError
from pyconflict.application.resolver_messages import is_package_not_found_message
from pyconflict.domain.entities import Conflict, InstallPlan, Package
from pyconflict.domain.repositories import IPackageRepository, IResolverDryRunPort


@dataclass
class CheckAddPackageRequest:
    """Request to check if a package can be added."""

    package_name: str
    version: Optional[str] = None


@dataclass
class CheckAddPackageResponse:
    """Response from checking a package."""

    safe_to_add: bool
    package: Package
    conflicts: List[Conflict]
    suggestions: List[str]
    caveats: List[str]
    resolver: str = ""
    plan: InstallPlan = field(default_factory=InstallPlan)
    resolution_error: Optional[str] = None


class CheckAddPackageUseCase:
    """Use case: Check if adding a package will cause conflicts via resolver dry-run."""

    def __init__(
        self,
        package_repo: IPackageRepository,
        resolver_dry_run: IResolverDryRunPort,
    ) -> None:
        self._package_repo = package_repo
        self._resolver_dry_run = resolver_dry_run

    def execute(self, request: CheckAddPackageRequest) -> CheckAddPackageResponse:
        requirement = self._format_requirement(request)
        dry_run = self._resolver_dry_run.dry_run_install(requirement)

        if is_package_not_found_message(dry_run.message):
            raise PackageNotFoundError(request.package_name, dry_run.message)

        resolved = dry_run.plan.resolved_version(request.package_name)
        package = self._load_package(request, str(resolved) if resolved else None)

        caveats = self._build_caveats(dry_run.plan)
        if not dry_run.success:
            return CheckAddPackageResponse(
                safe_to_add=False,
                package=package,
                conflicts=[],
                suggestions=[],
                caveats=caveats,
                resolver=dry_run.resolver,
                plan=dry_run.plan,
                resolution_error=dry_run.message,
            )

        return CheckAddPackageResponse(
            safe_to_add=True,
            package=package,
            conflicts=[],
            suggestions=[],
            caveats=caveats,
            resolver=dry_run.resolver,
            plan=dry_run.plan,
            resolution_error=None,
        )

    def _format_requirement(self, request: CheckAddPackageRequest) -> str:
        if request.version:
            return f"{request.package_name}=={request.version}"
        return request.package_name

    def _load_package(
        self, request: CheckAddPackageRequest, resolved_version: Optional[str]
    ) -> Package:
        if resolved_version:
            return self._package_repo.get_package(request.package_name, resolved_version)
        return self._package_repo.get_package(request.package_name, request.version)

    def _build_caveats(self, plan: InstallPlan) -> List[str]:
        caveats: List[str] = []
        if plan.uninstall:
            names = ", ".join(f"{c.name}=={c.version}" for c in plan.uninstall)
            caveats.append(f"Resolver would uninstall: {names}")
        if plan.install:
            extra = len(plan.install) - 1
            if extra > 0:
                caveats.append(
                    f"Resolver would install {len(plan.install)} packages "
                    f"(including {extra} dependencies)"
                )
        return caveats
