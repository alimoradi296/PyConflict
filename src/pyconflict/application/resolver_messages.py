"""Helpers for interpreting resolver output."""


def is_package_not_found_message(message: str) -> bool:
    lowered = message.lower()
    needles = (
        "no matching distribution",
        "could not find a version",
        "package was not found",
    )
    return any(n in lowered for n in needles)
