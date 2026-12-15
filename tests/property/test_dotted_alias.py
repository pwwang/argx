"""Properties for dotted namespace actions and their flat aliases."""
from __future__ import annotations

from hypothesis import assume, given, settings, strategies as st

from argx import ArgumentParser


def _segment():
    # A letter-led segment with an optional internal dash, so both plain and
    # hyphenated namespace keys (and unicode) are exercised.
    return st.tuples(
        st.text(alphabet="abλ中", min_size=1, max_size=3),
        st.text(alphabet="cdμ9", min_size=0, max_size=3),
    ).map(lambda parts: parts[0] + ("-" + parts[1] if parts[1] else ""))


def _hyphen_segment():
    return st.tuples(
        st.text(alphabet="abλ", min_size=1, max_size=2),
        st.text(alphabet="cdμ9", min_size=1, max_size=2),
    ).map(lambda parts: f"{parts[0]}-{parts[1]}")


@settings(max_examples=40, deadline=None, database=None)
@given(
    segs_a=st.lists(_segment(), min_size=2, max_size=3),
    segs_b=st.lists(_segment(), min_size=2, max_size=3),
    default_a=st.integers(-50, 50),
    provided_a=st.one_of(st.none(), st.integers(-50, 50)),
    default_b=st.lists(st.integers(-20, 20), min_size=0, max_size=3),
    provided_b=st.lists(st.integers(-20, 20), min_size=0, max_size=2),
)
def test_flat_dotted_alias_mirrors_nested_value(
    segs_a,
    segs_b,
    default_a,
    provided_a,
    default_b,
    provided_b,
):
    assume(segs_a[0] != segs_b[0])
    dest_a = ".".join(segs_a)
    dest_b = ".".join(segs_b)
    original_default_b = list(default_b)

    parser = ArgumentParser(add_help=False)
    parser.add_argument(f"--{dest_a}", type=int, default=default_a)
    parser.add_argument(
        f"--{dest_b}", action="append", type=int, default=default_b
    )

    argv = []
    if provided_a is not None:
        argv += [f"--{dest_a}", str(provided_a)]
    for item in provided_b:
        argv += [f"--{dest_b}", str(item)]

    ns = parser.parse_args(argv)

    def leaf(namespace, segments):
        value = namespace
        for segment in segments:
            value = getattr(value, segment)
        return value

    expected_a = provided_a if provided_a is not None else default_a
    assert leaf(ns, segs_a) == expected_a
    assert vars(ns)[dest_a] == expected_a
    assert getattr(ns, dest_a) == expected_a

    expected_b = original_default_b + provided_b
    assert leaf(ns, segs_b) == expected_b
    assert vars(ns)[dest_b] == expected_b
    assert vars(ns)[dest_b] is leaf(ns, segs_b)
    assert default_b == original_default_b

    assert {k for k in vars(ns) if "." in k} == {dest_a, dest_b}


@settings(max_examples=40, deadline=None, database=None)
@given(
    segs=st.lists(_hyphen_segment(), min_size=2, max_size=3),
    default=st.integers(-100, 100),
    provided=st.one_of(st.none(), st.integers(-100, 100)),
)
def test_dotted_namespace_preserves_hyphenated_keys(segs, default, provided):
    dest = ".".join(segs)
    parser = ArgumentParser(add_help=False)
    parser.add_argument(f"--{dest}", type=int, default=default)

    argv = [] if provided is None else [f"--{dest}", str(provided)]
    ns = parser.parse_args(argv)
    expected = default if provided is None else provided

    value = ns
    for segment in segs:
        value = getattr(value, segment)
    assert value == expected
    assert getattr(ns, dest) == expected
    assert vars(ns)[dest] == expected

    parent = ns
    for segment in segs[:-1]:
        parent = getattr(parent, segment)
    assert not hasattr(parent, segs[-1].replace("-", "_"))
