"""Properties for usage-line prefix formatting."""
from __future__ import annotations

import argparse
import re

from hypothesis import given, settings, strategies as st

from argx import ArgumentParser
from argx.formatter import ChargedHelpFormatter

_ANSI = re.compile(r"\x1b\[[0-9;]*m")


def _strip_ansi(text):
    return _ANSI.sub("", text)


@settings(max_examples=40, deadline=None, database=None)
@given(
    prog=st.from_regex(r"[a-z][a-z0-9_-]{0,5}", fullmatch=True),
    opts=st.lists(
        st.from_regex(r"[a-z][a-z0-9-]{0,5}", fullmatch=True),
        min_size=1,
        max_size=3,
        unique=True,
    ),
)
def test_usage_prefix_is_not_corrupted(prog, opts):
    parser = ArgumentParser(prog=prog, add_help=False)
    for opt in opts:
        parser.add_argument(f"--{opt}", action="store_true")

    formatter = parser._get_formatter()
    assert isinstance(formatter, ChargedHelpFormatter)
    actions = parser._actions
    groups = parser._mutually_exclusive_groups

    plain_formatter = argparse.HelpFormatter(prog=prog)
    if hasattr(plain_formatter, "color"):
        plain_formatter.color = False

    formatter.color = False
    charged_empty = formatter._format_usage(None, actions, groups, "")
    plain_empty = plain_formatter._format_usage(None, actions, groups, "")
    assert charged_empty == plain_empty
    assert "\x1b" not in charged_empty

    formatter.color = True
    charged_none = formatter._format_usage(None, actions, groups, None)
    plain_none = plain_formatter._format_usage(None, actions, groups, None)
    assert _strip_ansi(charged_none) == (
        plain_none[:5].capitalize() + plain_none[5:]
    )
    assert "\x1b" in charged_none
