"""Supercharged argparse for Python"""

__version__ = "0.4.7"

__all__ = [
    "ArgumentParser",
    "Namespace",
    "ONE_OR_MORE",
    "OPTIONAL",
    "PARSER",
    "REMAINDER",
    "SUPPRESS",
    "ZERO_OR_MORE",
]

_ARGPARSE_NAMES = (
    "Namespace",
    "ONE_OR_MORE",
    "OPTIONAL",
    "PARSER",
    "REMAINDER",
    "SUPPRESS",
    "ZERO_OR_MORE",
)
_SUBMODULES = ("parser", "utils", "action", "type_", "formatter")


def __getattr__(name: str):
    # Imported lazily: argx.parser pulls in argparse/simpleconf/typing, which
    # is not needed just to import argx.
    from importlib import import_module

    if name == "ArgumentParser":
        parser = import_module(f"{__name__}.parser")
        globals()["ArgumentParser"] = parser.ArgumentParser
        return globals()["ArgumentParser"]
    if name in _ARGPARSE_NAMES:
        import argparse

        for attr in _ARGPARSE_NAMES:
            globals()[attr] = getattr(argparse, attr)
        return globals()[name]
    if name in _SUBMODULES:
        module = import_module(f"{__name__}.{name}")
        globals()[name] = module
        return module
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
