import pytest
from argx import ArgumentParser


def test_format_help_idempotent_preserves_help():
    p = ArgumentParser(prog="prog", description="desc")
    a = p.add_argument("--foo", help="foo help")
    h1 = p.format_help()
    h2 = p.format_help()
    assert h1 == h2
    assert a.help == "foo help"


def test_parse_reentrant_append():
    p = ArgumentParser(prog="prog")
    p.add_argument("--x", action="append")
    ns1, _ = p.parse_known_args(["--x", "a", "--x", "b"])
    ns2, _ = p.parse_known_args(["--x", "a", "--x", "b"])
    assert ns1.x == ns2.x == ["a", "b"]
    ns3, _ = p.parse_known_args([])
    assert ns3.x in (None, [])


def test_dotted_namespace_alias():
    p = ArgumentParser(prog="prog")
    p.add_argument("--a.b", type=int, default=1)
    ns, rest = p.parse_known_args(["--a.b", "5"])
    assert rest == []
    assert ns.a.b == 5
    assert getattr(ns, "a.b") == 5
    # default sync as well
    ns2, _ = p.parse_known_args([])
    assert ns2.a.b == 1
    assert getattr(ns2, "a.b") == 1
    with pytest.raises(ValueError):
        p.add_argument("pos.name")
