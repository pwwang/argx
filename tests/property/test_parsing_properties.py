"""Properties for action defaults, parser reuse and rejection of bad input."""
from __future__ import annotations

import json

import pytest
from hypothesis import given, settings, strategies as st

from argx import ArgumentParser

_WORD = st.from_regex(r"[a-z0-9]{1,4}", fullmatch=True)


@st.composite
def _flag_case(draw):
    count = draw(st.integers(min_value=1, max_value=4))
    specs = []
    for i in range(count):
        action = draw(st.sampled_from(["store_true", "store_false"]))
        kind = draw(st.sampled_from(["absent", "none", "bool"]))
        default = draw(st.booleans()) if kind == "bool" else None
        specs.append((f"f{i}", action, kind, default))
    passed = draw(st.lists(st.booleans(), min_size=count, max_size=count))
    return specs, passed


@settings(max_examples=40, deadline=None, database=None)
@given(case=_flag_case())
def test_boolean_flag_actions_have_argparse_defaults(case):
    specs, passed = case
    parser = ArgumentParser(add_help=False)
    argv = []
    for (name, action, kind, default), is_passed in zip(specs, passed):
        kwargs = {"action": action}
        if kind != "absent":
            kwargs["default"] = default
        parser.add_argument(f"--{name}", **kwargs)
        if is_passed:
            argv.append(f"--{name}")

    ns = parser.parse_args(argv)
    for (name, action, kind, default), is_passed in zip(specs, passed):
        if is_passed:
            expected = action == "store_true"
        elif kind == "absent":
            expected = action == "store_false"
        else:
            expected = default
        assert getattr(ns, name) is expected


@settings(max_examples=30, deadline=None, database=None)
@given(
    segs=st.lists(
        st.from_regex(r"[a-z][a-z0-9]{0,3}", fullmatch=True),
        min_size=2,
        max_size=3,
    )
)
def test_dotted_positional_rejected_with_clear_error(segs):
    dest = ".".join(segs)
    parser = ArgumentParser(prog="p", add_help=False)
    with pytest.raises(ValueError) as exc:
        parser.add_argument(dest)
    message = str(exc.value)
    assert dest in message
    assert "optional" in message.lower()
    assert not isinstance(exc.value, IndexError)

    plain = ArgumentParser(prog="p", add_help=False)
    plain.add_argument("plain")
    assert plain.parse_args(["val"]).plain == "val"

    dotted = ArgumentParser(prog="p", add_help=False)
    dotted.add_argument(f"--{dest}", type=int)
    ns = dotted.parse_args([f"--{dest}", "7"])
    value = ns
    for segment in segs:
        value = getattr(value, segment)
    assert value == 7


@st.composite
def _clear_case(draw):
    action = draw(st.sampled_from(["clear_append", "clear_extend"]))
    default = draw(st.lists(_WORD, min_size=1, max_size=2))
    batches = draw(
        st.lists(
            st.lists(_WORD, min_size=1, max_size=3),
            min_size=2,
            max_size=3,
        )
    )
    return action, default, batches


@settings(max_examples=35, deadline=None, database=None)
@given(case=_clear_case())
def test_reused_parser_matches_fresh_parser_for_clear_actions(case):
    action, default, batches = case

    def make_parser():
        parser = ArgumentParser(add_help=False)
        parser.add_argument(
            "--item", action=action, nargs="+", default=list(default)
        )
        return parser

    reused = make_parser()
    for values in batches:
        argv = ["--item", *values]
        got = reused.parse_args(argv).item
        fresh = make_parser().parse_args(argv).item
        expected = [values] if action == "clear_append" else list(values)
        assert got == expected
        assert got == fresh


_SCALAR = st.one_of(
    st.integers(-100, 100),
    st.booleans(),
    st.text(alphabet="abc_λ", min_size=1, max_size=5),
)
_KEYS = st.from_regex(r"[a-z][a-z0-9_-]{0,4}", fullmatch=True)


@settings(max_examples=35, deadline=None, database=None)
@given(
    dict_payload=st.dictionaries(_KEYS, _SCALAR, min_size=1, max_size=4),
    bad_json_value=st.one_of(
        st.integers(),
        st.booleans(),
        st.lists(st.integers(), max_size=3),
        st.text(alphabet="abc", min_size=1, max_size=4),
    ),
    payloads=st.lists(
        st.from_regex(r"[a-z0-9]{1,4}", fullmatch=True),
        min_size=1,
        max_size=3,
    ),
)
def test_namespace_action_rejects_malformed_payloads_cleanly(
    dict_payload, bad_json_value, payloads
):
    parser = ArgumentParser(add_help=False)
    parser.add_argument("--payload", action="namespace")
    ns = parser.parse_args(["--payload", json.dumps(dict_payload)])
    assert vars(ns.payload) == dict_payload

    non_dict = ArgumentParser(add_help=False)
    non_dict.add_argument("--payload", action="namespace")
    with pytest.raises(SystemExit):
        non_dict.parse_args(["--payload", json.dumps(bad_json_value)])

    non_string = ArgumentParser(add_help=False)
    non_string.add_argument("--payload", action="namespace", nargs="+")
    with pytest.raises(SystemExit):
        non_string.parse_args(["--payload", *payloads])
