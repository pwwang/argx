"""Properties for help rendering state and add_help option formatting."""
from __future__ import annotations

from hypothesis import given, settings, strategies as st

from argx import ArgumentParser
from argx.action import HelpAction


@st.composite
def _arg_specs(draw):
    count = draw(st.integers(min_value=1, max_value=4))
    specs = []
    for i in range(count):
        kind = draw(
            st.sampled_from(["store", "nodefault", "store_true", "store_false"])
        )
        text = draw(
            st.text(alphabet="abcdeXYZ_-λ", min_size=1, max_size=10).filter(
                lambda s: s.strip() != ""
            )
        )
        trailing = draw(st.sampled_from(["", " ", "  "]))
        suffix = draw(st.integers(0, 99))
        specs.append((f"opt{i}", kind, f"m{i} {text}", trailing, suffix))
    return specs


@settings(max_examples=40, deadline=None, database=None)
@given(specs=_arg_specs())
def test_help_formatting_is_pure_and_honors_markers(specs):
    parser = ArgumentParser(prog="help-prog", add_help=False, color=False)
    for i, (name, kind, base_help, trailing, suffix) in enumerate(specs):
        if kind == "store":
            parser.add_argument(
                f"--{name}",
                default=f"dv{i}-{suffix}",
                help=base_help,
            )
        elif kind == "nodefault":
            parser.add_argument(
                f"--{name}",
                default=f"nd{i}-{suffix}",
                help=f"{base_help}[nodefault]{trailing}",
            )
        else:
            parser.add_argument(f"--{name}", action=kind, help=base_help)

    hidden_group = parser.add_argument_group("secret group", show=False)
    hidden_group.add_argument(
        "--hidden-opt", default="hidden-default-xyz", help="hidden help"
    )

    originals = [(action, action.help) for action in parser._actions]

    brief = parser.format_help(plus=False)
    assert all(action.help == original for action, original in originals)
    rich = parser.format_help(plus=True)
    assert all(action.help == original for action, original in originals)
    brief2 = parser.format_help(plus=False)
    rich2 = parser.format_help(plus=True)

    assert brief == brief2
    assert rich == rich2
    assert all(action.help == original for action, original in originals)

    assert "--hidden-opt" not in brief
    assert "--hidden-opt" in rich
    assert "[nodefault]" not in rich

    for i, (name, kind, base_help, trailing, suffix) in enumerate(specs):
        if kind == "store":
            assert f"[default: dv{i}-{suffix}]" in rich
        elif kind == "nodefault":
            assert f"[default: nd{i}-{suffix}]" not in rich
            assert f"m{i}" in rich


@settings(max_examples=40, deadline=None, database=None)
@given(
    prog=st.from_regex(r"[a-z][a-z0-9_-]{0,5}", fullmatch=True),
    opt=st.from_regex(r"[a-z][a-z0-9-]{0,5}", fullmatch=True),
    description=st.text(alphabet="abc XYZ_\n-", max_size=20),
    color=st.booleans(),
)
def test_color_option_controls_ansi_in_help(prog, opt, description, color):
    parser = ArgumentParser(
        prog=prog, description=description, color=color
    )
    parser.add_argument(f"--{opt}", help="an option")
    text = parser.format_help()
    assert ("\033" in text) == color
    assert parser.color is color


@st.composite
def _add_help_spec(draw):
    names = draw(
        st.lists(
            st.from_regex(r"[a-z]{1,4}", fullmatch=True),
            min_size=1,
            max_size=3,
            unique=True,
        )
    )
    tokens = []
    for index, name in enumerate(names):
        prefixes = ["-", "--"] if index == 0 else ["", "-", "--"]
        prefix = draw(st.sampled_from(prefixes))
        plus = draw(st.booleans())
        tokens.append(prefix + name + ("+" if plus else ""))
    as_string = draw(st.booleans())
    separator = draw(st.sampled_from([",", ", "]))
    return tokens, as_string, separator


@settings(max_examples=30, deadline=None, database=None)
@given(spec=_add_help_spec())
def test_add_help_option_names_are_normalized(spec):
    tokens, as_string, separator = spec
    add_help = separator.join(tokens) if as_string else tokens
    parser = ArgumentParser(prog="p", add_help=add_help)

    help_actions = [
        action
        for action in parser._actions
        if isinstance(action, HelpAction)
    ]
    assert len(help_actions) == 1

    expected = []
    for token in tokens:
        bare = token.lstrip("-")
        plus = bare.endswith("+")
        bare = bare.rstrip("+")
        prefix = "-" if len(bare) == 1 else "--"
        expected.append(prefix + bare + ("+" if plus else ""))

    assert help_actions[0].option_strings == expected
    assert ("more options" in (help_actions[0].help or "")) == any(
        token.endswith("+") for token in tokens
    )
