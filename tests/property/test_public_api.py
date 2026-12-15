"""Property for the package's explicit public export surface."""
from __future__ import annotations

import argx


def test_public_exports_are_explicit_and_complete():
    assert hasattr(argx, "__all__")
    names = list(argx.__all__)
    assert names
    assert len(names) == len(set(names))
    for name in names:
        assert not name.startswith("_")
        assert hasattr(argx, name)

    namespace = {}
    exec("from argx import *", namespace)
    exported = {key for key in namespace if not key.startswith("__")}
    assert exported == set(names)
    assert {"ArgumentParser", "Namespace"} <= set(names)
