"""Named registration for RLVR pipeline implementation classes."""

from __future__ import annotations

_STRATEGIES: dict[str, type] = {}
_FABRICATORS: dict[str, type] = {}
_EXPORTERS: dict[str, type] = {}
_EXHIBIT_GENERATORS: dict[str, type] = {}

__all__ = [
    "available_exhibit_generators",
    "available_exporters",
    "available_fabricators",
    "available_strategies",
    "get_exhibit_generator",
    "get_exporter",
    "get_fabricator",
    "get_strategy",
    "register_exhibit_generator",
    "register_exporter",
    "register_fabricator",
    "register_strategy",
]


def register_strategy(name: str, cls: type) -> None:
    _STRATEGIES[name] = cls


def get_strategy(name: str) -> type:
    try:
        return _STRATEGIES[name]
    except KeyError as exc:
        available = ", ".join(sorted(_STRATEGIES)) or "(none registered)"
        raise KeyError(
            f"unknown slice strategy {name!r}; available: {available}"
        ) from exc


def register_fabricator(name: str, cls: type) -> None:
    _FABRICATORS[name] = cls


def get_fabricator(name: str) -> type:
    try:
        return _FABRICATORS[name]
    except KeyError as exc:
        available = ", ".join(sorted(_FABRICATORS)) or "(none registered)"
        raise KeyError(
            f"unknown input fabricator {name!r}; available: {available}"
        ) from exc


def register_exporter(name: str, cls: type) -> None:
    _EXPORTERS[name] = cls


def get_exporter(name: str) -> type:
    try:
        return _EXPORTERS[name]
    except KeyError as exc:
        available = ", ".join(sorted(_EXPORTERS)) or "(none registered)"
        raise KeyError(
            f"unknown exporter {name!r}; available: {available}"
        ) from exc


def register_exhibit_generator(name: str, cls: type) -> None:
    _EXHIBIT_GENERATORS[name] = cls


def get_exhibit_generator(name: str) -> type:
    try:
        return _EXHIBIT_GENERATORS[name]
    except KeyError as exc:
        available = ", ".join(sorted(_EXHIBIT_GENERATORS)) or "(none registered)"
        raise KeyError(
            f"unknown exhibit generator {name!r}; available: {available}"
        ) from exc


def available_strategies() -> list[str]:
    return sorted(_STRATEGIES)


def available_fabricators() -> list[str]:
    return sorted(_FABRICATORS)


def available_exporters() -> list[str]:
    return sorted(_EXPORTERS)


def available_exhibit_generators() -> list[str]:
    return sorted(_EXHIBIT_GENERATORS)
