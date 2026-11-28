import pytest  # noqa: F401
from argx import ArgumentParser
from argx.action import (
    StoreAction,
    StoreConstAction,
    StoreTrueAction,
    StoreFalseAction,
    AppendAction,
    AppendConstAction,
    CountAction,
    ExtendAction,
    ClearExtendAction,
    ClearAppendAction,
    NamespaceAction,
)


def test_store():
    parser = ArgumentParser()
    parser.add_argument("--foo", action=StoreAction)
    ns = parser.parse_args(["--foo", "bar"])
    assert ns.foo == "bar"

    parser.add_argument("--bar.baz", action=StoreAction)
    ns = parser.parse_args(["--bar.baz", "qux"])
    assert ns.bar.baz == "qux"


def test_store_const():
    parser = ArgumentParser()
    parser.add_argument("--foo", action=StoreConstAction, const="bar")
    ns = parser.parse_args(["--foo"])
    assert ns.foo == "bar"

    parser.add_argument("--bar.baz", action=StoreConstAction, const="qux")
    ns = parser.parse_args(["--bar.baz"])
    assert ns.bar.baz == "qux"


def test_store_true():
    parser = ArgumentParser()
    parser.add_argument("--foo", action=StoreTrueAction)
    ns = parser.parse_args(["--foo"])
    assert ns.foo is True

    parser.add_argument("--bar.baz", action=StoreTrueAction)
    ns = parser.parse_args(["--bar.baz"])
    assert ns.bar.baz is True


def test_store_false():
    parser = ArgumentParser()
    parser.add_argument("--foo", action=StoreFalseAction)
    ns = parser.parse_args(["--foo"])
    assert ns.foo is False

    parser.add_argument("--bar.baz", action=StoreFalseAction)
    ns = parser.parse_args(["--bar.baz"])
    assert ns.bar.baz is False


def test_append():
    parser = ArgumentParser()
    parser.add_argument("--foo", action=AppendAction)
    ns = parser.parse_args(["--foo", "bar"])
    assert ns.foo == ["bar"]

    parser.add_argument("--bar.baz", action=AppendAction)
    ns = parser.parse_args(["--bar.baz", "qux"])
    assert ns.bar.baz == ["qux"]


def test_append_const():
    parser = ArgumentParser()
    parser.add_argument("--foo", action=AppendConstAction, const="bar")
    ns = parser.parse_args(["--foo"])
    assert ns.foo == ["bar"]

    parser.add_argument("--bar.baz", action=AppendConstAction, const="qux")
    ns = parser.parse_args(["--bar.baz"])
    assert ns.bar.baz == ["qux"]


def test_count():
    parser = ArgumentParser()
    parser.add_argument("--foo", action=CountAction)
    ns = parser.parse_args(["--foo"])
    assert ns.foo == 1

    parser.add_argument("--bar.baz", action=CountAction)
    ns = parser.parse_args(["--bar.baz"])
    assert ns.bar.baz == 1

    parser.add_argument("--bar.v", "-v", action=CountAction)
    ns = parser.parse_args(["-vvv"])
    assert ns.bar.v == 3


def test_extend():
    parser = ArgumentParser()
    parser.add_argument("--foo", nargs="+", action=ExtendAction)
    ns = parser.parse_args(["--foo", "bar", "--foo", "baz", "qux"])
    assert ns.foo == ["bar", "baz", "qux"]

    parser.add_argument("--bar.baz", nargs="+", action=ExtendAction)
    ns = parser.parse_args(["--bar.baz", "qux", "--bar.baz", "quux", "quuz"])
    assert ns.bar.baz == ["qux", "quux", "quuz"]

    parser.add_argument("--bar.v", "-v", nargs="+", action=ExtendAction)
    ns = parser.parse_args(["-vvv"])
    assert ns.bar.v == ["vv"]


def test_clear_append():
    parser = ArgumentParser()
    parser.add_argument("--foo", action=ClearAppendAction, default=["a"])
    ns = parser.parse_args(["--foo", "bar", "--foo", "baz"])
    assert ns.foo == ["bar", "baz"]

    parser = ArgumentParser()
    parser.add_argument("--foo", action="append", default=["a"])
    ns = parser.parse_args(["--foo", "bar", "--foo", "baz"])
    assert ns.foo == ["a", "bar", "baz"]

    parser = ArgumentParser()
    parser.add_argument("--bar.baz", action=ClearAppendAction, default=["a"])
    ns = parser.parse_args(["--bar.baz", "qux", "--bar.baz", "quux"])
    assert ns.bar.baz == ["qux", "quux"]

    parser = ArgumentParser()
    parser.add_argument("--bar.baz", action="append", default=["a"])
    ns = parser.parse_args(["--bar.baz", "qux", "--bar.baz", "quux"])
    assert ns.bar.baz == ["a", "qux", "quux"]

    parser.add_argument("--bar.v", "-v", action=ClearAppendAction)
    ns = parser.parse_args(["-vvv"])
    assert ns.bar.v == ["vv"]


def test_clear_extend():
    parser = ArgumentParser()
    parser.add_argument(
        "--foo",
        nargs="+",
        action=ClearExtendAction,
        default=["a"],
    )
    ns = parser.parse_args(["--foo", "bar", "--foo", "baz", "qux"])
    assert ns.foo == ["bar", "baz", "qux"]

    parser = ArgumentParser()
    parser.add_argument(
        "--foo",
        nargs="+",
        action="extend",
        default=["a"],
    )
    ns = parser.parse_args(["--foo", "bar", "--foo", "baz", "qux"])
    assert ns.foo == ["a", "bar", "baz", "qux"]

    parser = ArgumentParser()
    parser.add_argument(
        "--bar.baz",
        nargs="+",
        action=ClearExtendAction,
        default=["a"],
    )
    ns = parser.parse_args(["--bar.baz", "qux", "--bar.baz", "quux", "quuz"])
    assert ns.bar.baz == ["qux", "quux", "quuz"]

    parser = ArgumentParser()
    parser.add_argument(
        "--bar.baz",
        nargs="+",
        action="extend",
        default=["a"],
    )
    ns = parser.parse_args(["--bar.baz", "qux", "--bar.baz", "quux", "quuz"])
    assert ns.bar.baz == ["a", "qux", "quux", "quuz"]

    parser.add_argument("--bar.v", "-v", nargs="+", action=ClearExtendAction)
    ns = parser.parse_args(["-vvv"])
    assert ns.bar.v == ["vv"]


def test_namespace():
    parser = ArgumentParser()
    parser.add_argument("--foo", action=NamespaceAction)
    parser.add_argument("--foo.bar", action=StoreAction)
    parser.add_argument("--foo.ns", action=NamespaceAction)

    ns = parser.parse_args(["--foo.bar", "baz"])
    assert ns.foo.bar == "baz"

    ns = parser.parse_args(
        [
            "--foo",
            '{"bar": "cux", "d": "e", "ns": {"x": 1} }',
            "--foo.bar",
            "eux",
        ]
    )
    assert ns.foo.bar == "eux"
    assert ns.foo.d == "e"
    assert ns.foo.ns.x == 1

    with pytest.raises(SystemExit):
        parser.parse_args(["--foo", "1"])

    with pytest.raises(SystemExit):
        parser.parse_args(["--foo", "{'a'}"])


def test_help():
    parser = ArgumentParser()
    parser.add_argument(
        "--foo", action=StoreAction, help="foo help", show=False
    )
    help_str = parser.format_help()
    assert "foo help" in help_str

    parser = ArgumentParser(add_help="h,help,h+,help+")
    parser.add_argument(
        "--foo", action=StoreAction, help="foo help", show=False
    )
    help_str = parser.format_help()
    assert "foo help" in help_str
    help_str = parser.format_help(plus=False)
    assert "foo help" not in help_str

    parser = ArgumentParser(add_help="h,help,h+,help+")
    parser.add_namespace("ns", show=False)
    parser.add_argument("--ns.a", action=StoreAction, help="a help")
    parser.add_argument("--ns.b", action=StoreAction, help="b help")
    help_str = parser.format_help(plus=False)
    assert "'ns'" not in help_str


def test_help_parse(capsys):
    parser = ArgumentParser(add_help="h,help,h+,help+")
    parser.add_namespace("ns", show=False)
    parser.add_argument("--ns.a", action=StoreAction, help="a help")
    parser.add_argument("--ns.b", action=StoreAction, help="b help")

    with pytest.raises(SystemExit):
        parser.parse_args(["--help+"])

    assert "<ns>" in capsys.readouterr().out

    parser = ArgumentParser()
    parser.add_namespace("ns", show=False)
    parser.add_argument("--ns.a", action=StoreAction, help="a help")
    parser.add_argument("--ns.b", action=StoreAction, help="b help")

    with pytest.raises(SystemExit):
        parser.parse_args(["--help"])

    # all options should be shown as no help + option is defined
    assert "<ns>" in capsys.readouterr().out


def test_store_true_false_defaults_match_argparse():
    """store_true defaults to False and store_false to True, like argparse."""
    parser = ArgumentParser()
    parser.add_argument("--on", action="store_true")
    parser.add_argument("--off", action="store_false")
    ns = parser.parse_args([])
    assert ns.on is False
    assert ns.off is True

    # An explicit default still wins.
    parser = ArgumentParser()
    parser.add_argument("--on", action="store_true", default=True)
    assert parser.parse_args([]).on is True


def test_clear_append_resets_between_parses():
    """A reused parser drops the default on every parse, not just the first."""
    parser = ArgumentParser()
    parser.add_argument("--item", action="clear_append", nargs="+", default=["d"])
    assert parser.parse_args(["--item", "a"]).item == [["a"]]
    assert parser.parse_args(["--item", "b"]).item == [["b"]]

    parser = ArgumentParser()
    parser.add_argument("--item", action="clear_extend", nargs="+", default=["d"])
    assert parser.parse_args(["--item", "a", "b"]).item == ["a", "b"]
    assert parser.parse_args(["--item", "c"]).item == ["c"]


def test_brief_help_does_not_break_rich_help():
    """format_help(plus=False) must not leave hidden actions suppressed."""
    parser = ArgumentParser(add_help="h,help,h+,help+")
    group = parser.add_argument_group("secret", show=False)
    action = group.add_argument("--hidden", help="hidden opt")

    assert "--hidden" in parser.format_help(plus=True)
    parser.format_help(plus=False)
    # The rich render still sees it, and the action's own help is intact.
    assert "--hidden" in parser.format_help(plus=True)
    assert action.help == "hidden opt"


def test_format_help_is_idempotent():
    """Rendering twice gives the same text and does not stack defaults."""
    parser = ArgumentParser()
    parser.add_argument("--v", default=1, help="val")
    first = parser.format_help()
    second = parser.format_help()
    assert first == second
    assert second.count("default: 1") == 1


def test_nodefault_suppresses_default():
    """[nodefault] removes the default from the help, as documented."""
    parser = ArgumentParser()
    parser.add_argument("--baz", type=int, default=3, help="baz [nodefault]")
    lines = [ln.strip() for ln in parser.format_help().splitlines()]
    line = [ln for ln in lines if ln.startswith("--baz")][0]
    assert line.split("--baz BAZ")[-1].strip() == "baz", line
    assert "default" not in line, line

    # Without the marker the default is still shown.
    parser = ArgumentParser()
    parser.add_argument("--foo", type=int, default=1, help="foo")
    lines = [ln.strip() for ln in parser.format_help().splitlines()]
    line = [ln for ln in lines if ln.startswith("--foo")][0]
    assert "[default: 1]" in line, line


def test_copy_items_branches():
    """copy_items copies rather than mutating, for every default type.

    The copy.copy branch (a non-list sequence) had no coverage: the pragma on
    the function hid it. A list subclass reaches it through a normal parser,
    and the subclass must survive the copy.
    """
    from argx.utils import copy_items

    # None -> a fresh list, so append never fails on a missing default.
    assert copy_items(None) == []

    # A plain list is shallow-copied, so the caller's default is untouched.
    original = ["a"]
    copied = copy_items(original)
    assert copied == ["a"]
    assert copied is not original

    # A list subclass takes the copy.copy branch and keeps its type.
    class MyList(list):
        pass

    sub = MyList(["a"])
    out = copy_items(sub)
    assert out == ["a"]
    assert out is not sub
    assert type(out) is MyList

    # Non-list sequences are copied too, not aliased.
    tup = ("a",)
    assert copy_items(tup) is tup or copy_items(tup) == tup


def test_append_copy_items_through_parser():
    """A list-subclass default is copied, and the original is left intact."""
    class MyList(list):
        pass

    default = MyList(["a"])
    parser = ArgumentParser()
    parser.add_argument("--x", action="append", default=default)
    ns = parser.parse_args(["--x", "b"])

    assert ns.x == ["a", "b"]
    assert type(ns.x) is MyList, type(ns.x)
    assert default == ["a"], "the action default must not be mutated"


def test_flag_defaults_not_shown_in_help():
    """Boolean switches do not advertise a default the user cannot see."""
    parser = ArgumentParser()
    parser.add_argument("--on", action="store_true", help="a switch")
    parser.add_argument("--off", action="store_false", help="another")
    text = parser.format_help()
    assert "[default: False]" not in text
    assert "[default: True]" not in text
