from __future__ import annotations

from functools import wraps
from inspect import signature
from typing import TYPE_CHECKING, Any, Callable, TypeVar, cast
from argparse import Namespace

if TYPE_CHECKING:
    from os import PathLike

T = TypeVar("T", bound=type)


def import_pyfile(pyfile: PathLike[str] | str) -> dict[str, Any]:
    """Import a python file and return the globals dictionary"""
    import importlib.util

    spec = importlib.util.spec_from_file_location("config", pyfile)
    if spec is None or spec.loader is None:  # pragma: no cover
        raise ImportError(f"Cannot import python file: {pyfile}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    try:
        args: dict[str, Any] = module.args
    except AttributeError:
        raise AttributeError("No `args` variables found") from None
    return args


def get_ns_dest(namespace: Namespace, dest: str) -> tuple[Namespace, str]:
    """Get the namespace and the last part of the dest to update"""
    if "." not in dest:
        return namespace, dest

    # Split the destination into a list of keys
    keys = dest.split(".")
    ns = namespace
    for key in keys[:-1]:
        value = getattr(ns, key, None)
        if value is None:
            value = Namespace()
            setattr(ns, key, value)
        ns = value

    return ns, keys[-1]


def copy_items(items: Any) -> Any:
    """Copy items if needed, copied from argparse"""
    if items is None:
        return []
    # The copy module is used only in the 'append' and 'append_const'
    # actions, and it is needed only when the default value isn't a list.
    # Delay its import for speeding up the common case.
    if type(items) is list:
        return items[:]
    import copy

    return copy.copy(items)


def add_attribute(
    attr: str,
    default: Any = None,
    attr2: str | None = None,
    default2: Any = None,
) -> Callable[[T], T]:
    """Add an attribute to a class, working as a decorator

    Args:
        attr: The attribute name
        default: The default value
        attr2: The second attribute name
        default2: The second default value

    Returns:
        The decorator function
    """

    def deco(cls: T) -> T:
        # mypy flags instance access to __init__ as unsound because a subclass
        # could define an incompatible one. The decorator is applied to a class
        # it owns, so the cast states that intent.
        old_init = cast("Callable[..., Any]", cls.__init__)  # type: ignore[misc]

        @wraps(old_init)
        def new_init(self: Any, *args: Any, **kwargs: Any) -> Any:
            value = kwargs.pop(attr, default)
            setattr(self, attr, value)
            if attr2 is not None:
                value2 = kwargs.pop(attr2, default2)
                setattr(self, attr2, value2)
            return old_init(self, *args, **kwargs)

        # wraps() copies __doc__ and __name__ but keeps new_init's *args
        # signature, so carry the real one over: without it the decorated
        # class reports (self, *args, **kwargs) through inspect, which hides
        # every documented parameter from IDEs, sphinx and help().
        try:
            new_init.__signature__ = signature(old_init)  # type: ignore[attr-defined]
        except (ValueError, TypeError):  # pragma: no cover - builtins
            pass

        cls.__init__ = new_init  # type: ignore[misc]
        return cls

    return deco


def showable(obj: Any) -> bool:
    """Return True if the object is showable"""
    return getattr(obj, "show", True)


def format_title(title: str | None) -> str:
    """Format a group title"""
    if not title:  # argparse allows a group with no title
        return ""
    return ' '.join(map(lambda s: s[0].upper() + s[1:], title.split()))
