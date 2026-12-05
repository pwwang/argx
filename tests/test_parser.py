import json

import pytest  # noqa: F401
from pathlib import Path
from argx import ArgumentParser


def test_exit_on_void():
    parser = ArgumentParser(exit_on_void=False, fromfile_prefix_chars=None)
    parser.add_argument("--foo", action="store_true", default=False)
    ns = parser.parse_args([])
    assert ns.foo is False

    parser = ArgumentParser(exit_on_void=True)
    parser.add_argument("--foo", action="store_true", default=False)
    with pytest.raises(SystemExit):
        parser.parse_args([])


def test_add_subparser_directly():
    parser = ArgumentParser()
    subparser_foo = parser.add_subparser("foo", help="The foo command")
    subparser_bar = parser.add_subparser("bar")
    assert "foo" in subparser_foo.prog
    assert "bar" in subparser_bar.prog
    help_str = parser.format_help()
    assert "foo" in help_str
    assert "The bar command" in help_str
    assert "  {foo,bar}" not in help_str

    # by default, a command is required
    with pytest.raises(SystemExit):
        parser.parse_args([])


def test_namespace_options():
    parser = ArgumentParser()
    parser.add_argument("--foo.bar", action="store_true", default=False)
    parser.add_argument("--foo.baz.qux", action="store_true", default=False)
    parsed = parser.parse_args(["--foo.bar", "--foo.baz.qux"])
    assert parsed.foo.bar is True
    assert parsed.foo.baz.qux is True

    help_str = parser.format_help()
    assert "Namespace <foo>" in help_str

    with pytest.raises(ValueError):
        parser.add_namespace("foo")


def test_load_defaults_from_file():
    defaultsfile = Path(__file__).parent / "configs" / "defaults.toml"
    parser = ArgumentParser(fromfile_prefix_chars="@")
    parser.add_argument("-a", required=True, type=int)
    parser.add_argument("--ns.a-b", default=4, type=int)
    command = parser.add_command("status")
    command.add_argument("--branch")
    parsed = parser.parse_args([f"@{defaultsfile}", "status"])
    assert parsed.a == 1
    assert parsed.branch == "dev"
    assert getattr(parsed.ns, 'a-b') == 4

    defaultspy = Path(__file__).parent / "configs" / "defaults.py"
    parser = ArgumentParser(fromfile_prefix_chars="@")
    parser.add_argument("--ns.v", required=True, type=int)
    parser.add_argument("--ns.vv", required=True, type=int)
    parsed = parser.parse_args([f"@{defaultspy}", "--ns.vv", "3"])
    assert parsed.ns.v == 2
    assert parsed.ns.vv == 3

    bad_defaultspy = Path(__file__).parent / "configs" / "bad_defaults.py"
    parser = ArgumentParser(fromfile_prefix_chars="@")
    parser.add_argument("--ns.v", required=True, type=int)
    with pytest.raises(SystemExit):
        parser.parse_args([f"@{bad_defaultspy}"])


def test_load_from_config():
    configfile = Path(__file__).parent / "configs" / "config.toml"
    parser = ArgumentParser.from_configs(configfile, name="test_config")
    parsed = parser.parse_args("-d -b 2 cmd1 cmd11 -f 1".split())
    assert parsed.COMMAND == "cmd1"
    assert parsed.COMMAND2 == "cmd11"

    help_str = parser.format_help()
    assert "test_config" in help_str
    assert "Required Arguments" in help_str
    assert (
        help_str.find("Required Arguments")
        < help_str.find("Option")
    )
    # The newlines and spaces kept
    assert "                          - newline help" in help_str


def test_parse_known_args_parse_file_false():
    parser = ArgumentParser(fromfile_prefix_chars="@")
    parser.add_argument("-a", type=int)
    parsed, argv = parser.parse_known_args(
        ["@file.toml", "-a", "2"],
        fromfile_parse=False,
        fromfile_keep=True,
    )
    assert parsed.a == 2
    assert argv == ["@file.toml"]


def test_parse_known_args_with_txt():
    argsfile = Path(__file__).parent / "configs" / "args.txt"
    parser = ArgumentParser(fromfile_prefix_chars="@")
    parser.add_argument("-a", type=int)
    parsed, argv = parser.parse_known_args(
        [f"@{argsfile}", "-a", "2"],
        fromfile_parse=False,
        fromfile_keep=True,
    )
    assert parsed.a == 2
    assert argv == ["-b", "3"]


def test_pre_parse_hook():
    def pre_parse(parser, args, namespace):
        parser.add_argument("--bar", required=True)
        parser.add_argument("--a")
        parser.add_argument("--b")
        namespace.c = 3
        return args + ["--a", "2"]

    parser = ArgumentParser(pre_parse=pre_parse)
    parsed = parser.parse_args(["--bar", "1"])
    assert parsed.bar == "1"
    assert parsed.a == "2"
    assert parsed.c == 3


def test_pre_parse_hook_with_command():
    def pre_parse(parser, args, namespace):
        parser.add_argument("--bar", required=True)
        parser.add_argument("--a")
        parser.add_argument("--b")
        namespace.c = 3
        return args + ["--a", "2"]

    parser = ArgumentParser()
    parser.add_command("x", pre_parse=pre_parse)
    parsed = parser.parse_args(["x", "--bar", "1"])
    assert parsed.bar == "1"
    assert parsed.a == "2"
    assert parsed.c == 3


def test_different_help_option():
    parser = ArgumentParser(add_help="help")
    parser.add_argument("-h", required=True)
    parsed = parser.parse_args(["-h", "1"])
    assert parsed.h == "1"


def test_get_action():
    parser = ArgumentParser()
    parser.add_argument("--foo", action="store_true", default=False)
    ns = parser.add_namespace("ns")
    ns.add_argument("--bar", action="store_true", default=False)

    ns_action = parser.get_action("ns", include_ns_group=True)
    assert ns_action.name == "ns"

    foo_action = parser.get_action("foo")
    assert foo_action.default is False
    bar_action = parser.get_action("bar")
    assert bar_action.default is False

    assert parser.get_action("baz") is None


def test_print_help_file_is_positional():
    """print_help(file) keeps the argparse signature: file comes first."""
    import io

    parser = ArgumentParser(prog="x")
    buffer = io.StringIO()
    parser.print_help(buffer)
    assert "usage" in buffer.getvalue().lower()

    buffer2 = io.StringIO()
    parser.print_help(file=buffer2)
    assert "usage" in buffer2.getvalue().lower()


def test_add_help_accepts_prefixed_names():
    """add_help tolerates options that already carry their dashes."""
    cases = {
        "h,help": ["-h", "--help"],
        "-h,--help": ["-h", "--help"],
        "--help": ["--help"],
        "h": ["-h"],
    }
    for spec, expected in cases.items():
        parser = ArgumentParser(prog="x", add_help=spec)
        options = [o for a in parser._actions for o in a.option_strings]
        assert options == expected, f"{spec!r} produced {options}"


def test_add_help_keeps_plus_variants():
    parser = ArgumentParser(prog="x", add_help="h,help,h+,help+")
    options = [o for a in parser._actions for o in a.option_strings]
    assert options == ["-h", "--help", "-h+", "--help+"]


def test_add_argument_group_without_title():
    """argparse allows an untitled group; rendering it must not crash."""
    parser = ArgumentParser(prog="x", add_help=False)
    parser.add_argument_group()
    assert parser.format_help()


def test_color_false_disables_ansi():
    """color=False removes the escape codes that break piped output."""
    parser = ArgumentParser(prog="x", color=False)
    assert "\033" not in parser.format_help()

    parser = ArgumentParser(prog="x", color=True)
    assert "\033" in parser.format_help()

    # And it survives the subparser path, which forwards color to parser_class.
    parser = ArgumentParser(prog="x", color=False)
    sub = parser.add_subparser("run")
    sub.add_argument("--n")
    assert "\033" not in parser.format_help()


def test_namespace_options_keep_flat_dotted_keys_in_sync():
    """Dotted dests keep a flat alias that mirrors the nested value.

    argparse's own default pass sets every action.dest as a flat attribute, so
    vars(args)['foo.bar'] used to hold the default beside the nested
    args.foo.bar. 0.4.7 keeps the flat key but refreshes it with the parsed
    value, so consumers that read or delete it keep working.
    """
    parser = ArgumentParser()
    parser.add_argument("--foo.bar", type=int)
    parser.add_argument("--foo.baz", type=int, default=42)
    ns = parser.parse_args(["--foo.bar", "1"])

    assert ns.foo.bar == 1
    assert ns.foo.baz == 42
    # Overridden and defaulted values both mirror the nested namespace.
    assert vars(ns)["foo.bar"] == ns.foo.bar == 1
    assert vars(ns)["foo.baz"] == ns.foo.baz == 42

    # The documented namespace-action example keeps nested values too.
    parser = ArgumentParser()
    parser.add_argument("--foo", action="namespace")
    parser.add_argument("--foo.bar", type=int)
    parser.add_argument("--foo.baz", type=int)
    parser.add_argument("--foo.qux", type=int)
    ns = parser.parse_args(
        ["--foo", '{"bar": 1, "baz": 2, "qux": 3}', "--foo.qux", "4"]
    )
    assert vars(ns.foo) == {"bar": 1, "baz": 2, "qux": 4}, vars(ns.foo)
    assert vars(ns)["foo.qux"] == ns.foo.qux == 4

    # A parser without dotted dests gains no dotted keys.
    parser = ArgumentParser()
    parser.add_argument("--bar", type=int)
    ns = parser.parse_args(["--bar", "1"])
    assert not [k for k in vars(ns) if "." in k], vars(ns)


def test_flat_dotted_alias_agrees_across_access_paths():
    """Every way of reading a dotted dest returns the parsed value."""
    parser = ArgumentParser()
    parser.add_argument("--foo.bar", type=int, default=42)
    ns = parser.parse_args(["--foo.bar", "7"])

    assert ns.foo.bar == 7
    assert vars(ns)["foo.bar"] == 7
    assert getattr(ns, "foo.bar") == 7
    # The concrete wrong-value symptom: flat vars() serialised the stale default.
    dotted = {k: v for k, v in vars(ns).items() if "." in k}
    assert json.loads(json.dumps(dotted))["foo.bar"] == 7


def test_flat_dotted_alias_shares_container_identity():
    """The flat alias references the nested value, not a copy of it.

    A mutable container (here, the list built by ``append``) must be shared
    between both access paths, as it was with argparse's own default pass, so a
    consumer mutating one of them sees the change through the other.
    """
    parser = ArgumentParser()
    parser.add_argument("--l.v", action="append", default=["a"])
    ns = parser.parse_args(["--l.v", "b"])

    assert ns.l.v == ["a", "b"]
    assert vars(ns)["l.v"] == ["a", "b"]
    assert vars(ns)["l.v"] is ns.l.v


def test_deleting_flat_dotted_keys_does_not_raise():
    """A downstream consumer deletes the flat dotted aliases (as immunopipe did)."""
    parser = ArgumentParser()
    parser.add_argument("--gbatch.profile", default="default")
    parser.add_argument("--gbatch.assay", default="rna")
    parser.add_argument("--gbatch.workdir", default=".")
    ns = parser.parse_args(
        ["--gbatch.profile", "custom", "--gbatch.assay", "atac"]
    )

    names = [k for k in vars(ns) if "." in k]
    assert names
    for name in names:
        delattr(ns, name)
    assert not [k for k in vars(ns) if "." in k]


# Every extension the loaders resolve, with a body valid for each format.
# .json and .toml need no extra; .yaml/.ini/.env need argx[yaml|ini|env];
# .j2 and .liq need argx[jinja2] and argx[liquid].
CONFIG_CASES = {
    "json": '{"foo": 1, "bar": 2}',
    "toml": "foo = 1\nbar = 2\n",
    "yaml": "foo: 1\nbar: 2\n",
    "yml": "foo: 1\nbar: 2\n",
    "ini": "[DEFAULT]\nfoo = 1\nbar = 2\n",
    "conf": "[DEFAULT]\nfoo = 1\nbar = 2\n",
    "cfg": "[DEFAULT]\nfoo = 1\nbar = 2\n",
    "env": "foo=1\nbar=2\n",
    "json.j2": '{"foo": {{ 1 }}, "bar": 2}',
    "yaml.j2": "foo: {{ 1 }}\nbar: 2\n",
    "toml.j2": "foo = {{ 1 }}\nbar = 2\n",
    "ini.j2": "[DEFAULT]\nfoo = 1\nbar = 2\n",
    "env.j2": "foo=1\nbar=2\n",
    "json.liq": '{"foo": {{ 1 }}, "bar": 2}',
    "yaml.liq": "foo: {{ 1 }}\nbar: 2\n",
    "toml.liq": "foo = {{ 1 }}\nbar = 2\n",
    "ini.liq": "[DEFAULT]\nfoo = 1\nbar = 2\n",
    "env.liq": "foo=1\nbar=2\n",
}


def test_config_file_formats(tmp_path):
    """Every documented config extension loads, and the templated ones too.

    A missing optional dependency skips only that case, so a bare install still
    exercises .json and .toml and an install with the extras covers the full
    matrix.
    """
    missing = []
    for ext, body in CONFIG_CASES.items():
        path = tmp_path / f"config.{ext}"
        path.write_text(body)
        parser = ArgumentParser(fromfile_prefix_chars="@")
        parser.add_argument("--foo")
        parser.add_argument("--bar")
        try:
            ns = parser.parse_args([f"@{path}"])
        except (ImportError, ModuleNotFoundError):
            missing.append(ext)
            continue
        assert str(ns.foo) == "1", (ext, ns)
        assert str(ns.bar) == "2", (ext, ns)

    # These two must never depend on an optional package.
    assert "json" not in missing, missing
    assert "toml" not in missing, missing


def test_dependency_free_formats(tmp_path):
    """json and toml work with no optional dependency at all."""
    for ext, body in (
        ("json", '{"foo": 1}'),
        ("toml", "foo = 1\n"),
    ):
        path = tmp_path / f"c.{ext}"
        path.write_text(body)
        parser = ArgumentParser(fromfile_prefix_chars="@")
        parser.add_argument("--foo")
        assert str(parser.parse_args([f"@{path}"]).foo) == "1", ext


def test_dotted_positional_rejected_clearly():
    """A dotted positional name raises a clear ValueError, not IndexError.

    Namespace dests are derived from the option string, so a positional has
    nothing to derive from. argparse accepts "a.b" and stores a literal
    attribute, which is not reachable as ns.a.b, so rejecting it is clearer.
    """
    # import pytest

    parser = ArgumentParser(prog="t")
    with pytest.raises(ValueError) as exc:
        parser.add_argument("a.b")

    message = str(exc.value)
    assert "a.b" in message
    assert "optional" in message
    # Not an IndexError leaking out of an empty option_strings list.
    assert not isinstance(exc.value, IndexError)

    # A plain positional is still fine.
    parser = ArgumentParser(prog="t")
    parser.add_argument("plain")
    assert parser.parse_args(["x"]).plain == "x"

    # A dotted optional is still the documented namespace feature.
    parser = ArgumentParser(prog="t")
    parser.add_argument("--group.name")
    assert parser.parse_args(["--group.name", "v"]).group.name == "v"


def test_parents_default_is_not_shared():
    """parents defaults to None, so no module-level list is shared.

    A shared mutable default is harmless only while nothing mutates it. Building
    two parsers must not have them see each other's parents.
    """
    import inspect

    sig = inspect.signature(ArgumentParser.__init__)
    assert sig.parameters["parents"].default is None, sig

    parent = ArgumentParser(add_help=False)
    parent.add_argument("--shared", help="from the parent")

    # No parents: independent, and neither inherits --shared.
    a = ArgumentParser(prog="a", add_help=False)
    b = ArgumentParser(prog="b", add_help=False)
    assert a.get_action("shared") is None
    assert b.get_action("shared") is None

    # Passing a parent still works.
    child = ArgumentParser(prog="c", add_help=False, parents=[parent])
    assert child.get_action("shared") is not None

    # The parent list passed in is not retained or mutated by construction.
    given = [parent]
    ArgumentParser(prog="d", add_help=False, parents=given)
    assert given == [parent], given


def test_init_signature_is_introspectable():
    """add_attribute must not erase the decorated __init__ signature.

    The decorator wraps __init__ to pop extra keyword arguments. Without
    functools.wraps and __signature__, every parameter disappears and the class
    reports (self, *args, **kwargs), which hides the documented arguments from
    IDEs, sphinx and help().
    """
    import inspect

    sig = inspect.signature(ArgumentParser.__init__)
    names = list(sig.parameters)

    # The parameters documented in the docstring must all be visible.
    for expected in (
        "prog", "usage", "description", "epilog", "parents",
        "formatter_class", "prefix_chars", "fromfile_prefix_chars",
        "argument_default", "conflict_handler", "add_help",
        "allow_abbrev", "exit_on_error", "exit_on_void", "pre_parse",
        "color",
    ):
        assert expected in names, f"{expected} missing from {names}"

    # No varargs swallow the signature.
    assert "args" not in names, names
    assert "kwargs" not in names, names

    # __doc__ and __name__ survive too.
    assert ArgumentParser.__init__.__name__ == "__init__"
    assert "Create an ArgumentParser" in (ArgumentParser.__init__.__doc__ or "")
