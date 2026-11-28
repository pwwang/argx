from __future__ import annotations

import re
from typing import TYPE_CHECKING, Callable, Iterable, List, Tuple
from argparse import (
    SUPPRESS,
    Action,
    HelpFormatter,
    _SubParsersAction,
)
from gettext import gettext as _

from .utils import showable

if TYPE_CHECKING:
    from argparse import _MutuallyExclusiveGroup


def style(text: str, color: bool = True) -> str:
    """Bold + underline `text` when color is on, otherwise return it unchanged."""
    if not color:
        return text
    return f"\033[1m\033[4m{text}\033[0m\033[0m"


def _wrap_text(text: str, width: int, indent: str = "") -> List[str]:
    """Wrap text to width and keep the indent"""
    import textwrap

    def _wrap_line(line: str) -> List[str]:
        leading_space = line[: len(line) - len(line.lstrip())]
        rest_text = line[len(leading_space) :]
        if rest_text.startswith("- "):
            leading_space += "  "
        return textwrap.wrap(
            line,
            width,
            initial_indent=indent,
            subsequent_indent=leading_space + indent,
        )

    lines = text.splitlines()
    out = []
    for line in lines:
        out.extend(_wrap_line(line))
    return out


class ChargedHelpFormatter(HelpFormatter):
    """Help formatter for pyparam"""

    # Set by ArgumentParser.format_help so the usage line obeys `color`.
    color: bool = True

    def _format_action(self, action: Action) -> str:
        """Skip header for subparsers"""
        if isinstance(action, _SubParsersAction):
            parts = []
            for subaction in self._iter_indented_subactions(action):
                parts.append(super()._format_action(subaction))
            return self._join_parts(parts)

        return super()._format_action(action)

    def _format_usage(
        self,
        usage: str | None,
        actions: Iterable[Action],
        groups: Iterable[_MutuallyExclusiveGroup],
        prefix: str | None,
    ) -> str:
        prefix_is_none = prefix is None
        out = super()._format_usage(usage, actions, groups, prefix)
        len_prefix = (
            len(_("usage: ").rstrip(" :"))
            if prefix is None
            else len(prefix)
        )
        prefix, rest = out[:len_prefix], out[len_prefix:]

        if prefix_is_none:
            return f"{style(prefix.capitalize(), self.color)}{rest}"

        if prefix:  # pragma: no cover
            # Highlight the prefix if there is one
            return f"{style(prefix, self.color)}{rest}"

        return out

    def _metavar_formatter(
        self,
        action: Action,
        default_metavar: str,
    ) -> Callable[[int], Tuple[str, ...]]:
        """Format metavar in case there are namespace in it"""
        fmt = super()._metavar_formatter(action, default_metavar)

        def format(tuple_size: int) -> Tuple[str, ...]:
            result = fmt(tuple_size)
            return tuple(
                r.split(".")[-1] if isinstance(r, str) else r for r in result
            )

        return format

    def add_arguments(
        self,
        actions: Iterable[Action],
        plus: bool = True,
    ) -> None:
        """Add arguments to the formatter

        Modify to handle plus.

        `plus` defaults to True so this stays callable with just `actions`, the
        way argparse's `HelpFormatter.add_arguments` is.
        """
        for action in actions:
            if not plus and not showable(action):
                action.help = SUPPRESS

            # Boolean flags carry a default now that it matches argparse, but
            # "[default: False]" on every switch is noise the user cannot see
            # in the help anyway. `[default: ...]` stays for real values.
            # Duck-typed: argx's flag actions subclass StoreConstAction, not
            # argparse's _StoreTrueAction, so isinstance would miss them.
            is_flag_default = (
                action.nargs == 0  # store_true / store_false / bool store_const
                and action.const is not None
                and isinstance(action.const, bool)
                and isinstance(action.default, bool)
            )

            # [nodefault] must be consumed BEFORE the default is appended.
            # Stripping it afterwards left "--baz baz [default: 3]" behind,
            # which is the opposite of what the marker asks for.
            wants_no_default = (
                isinstance(action.help, str)
                and action.help.rstrip().endswith("[nodefault]")
            )
            if wants_no_default and isinstance(action.help, str):
                action.help = action.help.rstrip()[:-11].rstrip()

            if (
                action.help is not SUPPRESS
                and action.default is not None
                and action.default is not SUPPRESS
                and not is_flag_default
                and not wants_no_default
            ):
                help = action.help or ""

                if not re.search(r"\[(?:no)?default: ", help):
                    sep = "\n" if "\n" in help else " " if help else ""
                    action.help = (
                        f"{help}{sep}[default: %(default)s]"
                    )

            self.add_argument(action)

    def _split_lines(self, text: str, width: int) -> List[str]:
        return _wrap_text(text, width)

    def _fill_text(self, text: str, width: int, indent: str) -> str:
        return "\n".join(_wrap_text(text, width, indent))
