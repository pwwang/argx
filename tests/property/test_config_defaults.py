"""Properties for loading defaults from non-Python config files."""
from __future__ import annotations

import json

from hypothesis import HealthCheck, given, settings, strategies as st

from argx import ArgumentParser

_KEYS = st.from_regex(r"k[a-z]{0,4}", fullmatch=True)
_VALUES = st.one_of(
    st.integers(-1000, 1000),
    st.text(alphabet="abc xyz_-", min_size=1, max_size=8),
    st.booleans(),
)


@settings(
    max_examples=40,
    deadline=None,
    database=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)
@given(
    conf=st.dictionaries(_KEYS, _VALUES, min_size=1, max_size=4),
    dotted=st.integers(-50, 50),
)
def test_fromfile_non_python_config_applies_defaults(tmp_path, conf, dotted):
    full_conf = dict(conf)
    full_conf["grp"] = {"val": dotted}
    path = tmp_path / "conf.json"
    path.write_text(json.dumps(full_conf), encoding="utf-8")

    parser = ArgumentParser(fromfile_prefix_chars="@", add_help=False)
    for key in conf:
        parser.add_argument(f"--{key}", required=True)
    parser.add_argument("--grp.val", type=int, required=True)

    ns = parser.parse_args([f"@{path}"])

    for key, value in conf.items():
        assert getattr(ns, key) == value
    assert ns.grp.val == dotted
