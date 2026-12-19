"""Properties for the pre_parse hook attribute."""
from __future__ import annotations

from hypothesis import given, settings, strategies as st

from argx import ArgumentParser

_WORD = st.from_regex(r"[a-z0-9][a-z0-9_-]{0,4}", fullmatch=True)


@settings(max_examples=40, deadline=None, database=None)
@given(
    base=st.lists(_WORD, max_size=3),
    injected1=_WORD,
    injected2=_WORD,
)
def test_pre_parse_hook_is_public_and_swappable(base, injected1, injected2):
    calls = []

    def hook1(parser, args, namespace):
        calls.append("hook1")
        return list(args) + ["--item", injected1]

    def hook2(parser, args, namespace):
        calls.append("hook2")
        return list(args) + ["--item", injected2]

    def hook_none(parser, args, namespace):
        calls.append("none")
        return None

    parser = ArgumentParser(add_help=False, pre_parse=hook1)
    parser.add_argument("--item", action="append")
    assert parser.pre_parse is hook1

    argv = []
    for value in base:
        argv += ["--item", value]

    ns1 = parser.parse_args(argv)
    assert calls == ["hook1"]
    assert ns1.item == base + [injected1]

    parser.pre_parse = hook2
    assert parser.pre_parse is hook2
    ns2 = parser.parse_args(argv)
    assert calls == ["hook1", "hook2"]
    assert ns2.item == base + [injected2]

    parser.pre_parse = hook_none
    assert parser.pre_parse is hook_none
    ns3 = parser.parse_args(argv)
    assert calls == ["hook1", "hook2", "none"]
    assert ns3.item == (base if base else None)
