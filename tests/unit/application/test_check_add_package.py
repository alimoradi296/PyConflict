"""Tests for CheckAddPackageUseCase."""

from typing import Dict, List, Optional

import pytest
from packaging.specifiers import SpecifierSet
from packaging.version import Version

from pyconflict.application.exceptions import PackageNotFoundError
from pyconflict.application.use_cases.check_add_package import (
    CheckAddPackageRequest,
    CheckAddPackageUseCase,
)
from pyconflict.domain.entities import (
    Dependency,
    DryRunInstallResult,
    InstallPlan,
    Package,
    PlanChange,
)
from pyconflict.domain.repositories import IPackageRepository, IResolverDryRunPort


class MockPackageRepository(IPackageRepository):
    def __init__(self) -> None:
        self._packages: Dict[str, Package] = {}

    def add_package(self, name: str, package: Package) -> None:
        self._packages[name.lower()] = package

    def get_package(self, name: str, version: Optional[str] = None) -> Package:
        key = name.lower()
        if version:
            pkg = self._packages.get(key)
            if pkg and str(pkg.version) == version:
                return pkg
            return Package(name=name, version=Version(version), dependencies=[])
        package = self._packages.get(key)
        if not package:
            from pyconflict.application.exceptions import PackageNotFoundError

            raise PackageNotFoundError(name)
        return package

    def get_latest_stable(self, name: str, python_version: Optional[Version] = None) -> Version:
        return self.get_package(name).version

    def get_all_versions(self, name: str) -> List[Version]:
        return [self.get_package(name).version]


class MockResolver(IResolverDryRunPort):
    def __init__(self, result: DryRunInstallResult) -> None:
        self._result = result
        self.last_requirement: Optional[str] = None

    def dry_run_install(self, requirement: str) -> DryRunInstallResult:
        self.last_requirement = requirement
        return self._result


def _requests_package() -> Package:
    return Package(
        name="requests",
        version=Version("2.31.0"),
        dependencies=[
            Dependency(
                name="urllib3",
                specifier=SpecifierSet(">=1.21.1,<3"),
            )
        ],
    )


def test_check_add_safe_when_resolver_succeeds():
    package_repo = MockPackageRepository()
    package_repo.add_package("requests", _requests_package())
    dry_run = DryRunInstallResult(
        success=True,
        resolver="uv",
        message="",
        plan=InstallPlan(
            install=[PlanChange("requests", "2.31.0", "install")],
        ),
    )
    use_case = CheckAddPackageUseCase(package_repo, MockResolver(dry_run))
    response = use_case.execute(CheckAddPackageRequest(package_name="requests"))
    assert response.safe_to_add is True
    assert response.resolver == "uv"
    assert response.plan.install[0].name == "requests"


def test_check_add_unsafe_when_resolver_fails():
    package_repo = MockPackageRepository()
    package_repo.add_package("django", Package(name="django", version=Version("3.2.0")))
    dry_run = DryRunInstallResult(
        success=False,
        resolver="pip",
        message="ResolutionImpossible: dependency conflict",
        plan=InstallPlan(),
    )
    use_case = CheckAddPackageUseCase(package_repo, MockResolver(dry_run))
    response = use_case.execute(CheckAddPackageRequest(package_name="django", version="3.2.0"))
    assert response.safe_to_add is False
    assert "ResolutionImpossible" in (response.resolution_error or "")


def test_check_add_formats_pinned_requirement():
    package_repo = MockPackageRepository()
    package_repo.add_package("django", Package(name="django", version=Version("4.2.0")))
    resolver = MockResolver(
        DryRunInstallResult(success=True, resolver="uv", message="", plan=InstallPlan())
    )
    use_case = CheckAddPackageUseCase(package_repo, resolver)
    use_case.execute(CheckAddPackageRequest(package_name="django", version="4.2.0"))
    assert resolver.last_requirement == "django==4.2.0"


def test_check_add_package_not_found_from_resolver():
    package_repo = MockPackageRepository()
    dry_run = DryRunInstallResult(
        success=False,
        resolver="pip",
        message="ERROR: No matching distribution found for ghostpkg",
        plan=InstallPlan(),
    )
    use_case = CheckAddPackageUseCase(package_repo, MockResolver(dry_run))
    with pytest.raises(PackageNotFoundError):
        use_case.execute(CheckAddPackageRequest(package_name="ghostpkg"))


def test_check_add_caveats_list_uninstalls():
    package_repo = MockPackageRepository()
    package_repo.add_package("foo", Package(name="foo", version=Version("1.0.0")))
    dry_run = DryRunInstallResult(
        success=True,
        resolver="uv",
        message="",
        plan=InstallPlan(
            install=[PlanChange("foo", "1.0.0", "install")],
            uninstall=[PlanChange("bar", "0.9.0", "uninstall")],
        ),
    )
    use_case = CheckAddPackageUseCase(package_repo, MockResolver(dry_run))
    response = use_case.execute(CheckAddPackageRequest(package_name="foo"))
    assert any("uninstall" in c.lower() for c in response.caveats)
