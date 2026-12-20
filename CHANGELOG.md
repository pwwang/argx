# Changelog

All notable changes to `argx` are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
[semantic versioning](https://semver.org/spec/v2.0.0.html). The released version number lives in
`argx/__init__.py`; `pyproject.toml` reads it through `dynamic = ["version"]`.

## 0.4.8

- fix: keep flat dotted aliases and give them the parsed value
- test: pin flat dotted alias identity and correct the dict-branch comment
- test: document implicit invariants and add counterexample/xfail tests (#4)
- test: add property tests for historical bug fixes (#6)
- perf: make argx import lazy; defer parser/simpleconf/pathlib (import ~280x faster) (#5)

## 0.4.7

### Fixed

- 0.4.6 removed the flat dotted aliases from the parsed namespace, which was a breaking change in a
  patch release. Code that read or deleted a key such as `vars(args)["foo.bar"]` raised
  `AttributeError: 'Namespace' object has no attribute 'foo.bar'`, as a downstream consumer did with
  `delattr(cfg, f"gbatch.{key}")`. The aliases are kept again, and they now carry the value that was
  actually parsed instead of the stale default written by argparse's default pass. The nested
  `args.foo.bar` form is unchanged and the flat key references the same object.

### Changed

- The flat dotted aliases remain deprecated and will be removed in a future minor release, not in a
  patch release.

## 0.4.6

### Fixed

- `store_true` and `store_false` defaulted to `None` instead of `False` and `True`, so an unset flag
  serialised as `null` and `if args.flag is False` never matched. An explicit `default=` still wins.
- `[nodefault]` in an argument's help was stripped *after* the default was appended, so the default
  appeared anyway. The marker is now consumed first and the default is skipped, matching the README.
- `clear_append` and `clear_extend` kept their `received` flag between parses, so a reused parser
  accumulated the previous parse's values instead of clearing them again.
- `format_help(plus=False)` wrote `SUPPRESS` into every action of a hidden group and never restored
  it, permanently hiding those options from a later `--help+`. Help text is now snapshotted and
  restored around the render.
- `print_help(file)` accepted `file` as a keyword after `plus`, so `print_help(sys.stderr)` silently
  wrote to stdout. `file` is positional again, as in `argparse`.
- `add_help` mangled option names that already carried dashes: `add_help="-h,--help"` produced
  `---h` and `----help`. Names are normalised now.
- `add_argument_group()` with no title raised `TypeError` while sorting `None` against a string.
  An untitled group now renders, as `argparse` allows.
- `color=False` did not remove the ANSI escapes from the help output, so piped output carried them.
  Styling now honours the flag on every supported python version.
- Dotted namespace dests left flat duplicates in the parsed namespace: `--foo.bar` produced
  `vars(args)["foo.bar"] = None` beside the nested `args.foo.bar`, leaking into `vars()`,
  `json.dumps()` and `**kwargs` use. The flat keys are dropped after parsing.
- `add_argument("a.b")` raised `IndexError: list index out of range`. Namespace dests are derived
  from the option string, so a positional with a dot in its name now raises a `ValueError` that
  names the argument and points at the optional form.
- `copy_items` carried `# pragma: no cover` while being called from five places, so its non-list
  branch was never measured. Removing the pragma exposed the gap; a list subclass default now
  covers it, and the copy is asserted not to mutate the original default.
- `add_attribute` replaced `__init__` without `functools.wraps` or `__signature__`, so
  `inspect.signature(ArgumentParser)` reported `(*args, **kwargs)` and the class docstring was
  blank. All documented parameters are introspectable again.

### Changed

- `ArgumentParser(parents=[])` became `parents: Sequence[ArgumentParser] | None = None`. The empty
  list is substituted at the call site because `argparse` itself rejects `None` with
  `TypeError: 'NoneType' object is not iterable`.
- `mypy` now runs in full `strict` mode. The previous config disabled three error codes for the whole
  package, turned `strict_optional` off and ignored unused `# type: ignore` comments. Every one of the
  32 issues strict mode reported was fixed rather than suppressed where a real annotation was possible:
  generic parameters (`_SubParsersAction`, `dict`, `Type`, `PathLike`), unannotated `__init__` helpers
  and private methods, and two genuine narrowing gaps in `_add_action`. Attributes created by
  `add_attribute` are declared on their classes, and the remaining `# type: ignore` comments each name
  the specific check they silence.
- Flake8 configuration moved from `tox.ini` to `.flake8`. `tox.ini` held only a `[flake8]` section,
  and flake8 does not read `pyproject.toml`, so deleting it without a replacement would have
  silently dropped the `ignore = E203, W503` and per-file ignore rules.

### Added

- Optional dependencies for every documented config format: `argx[yaml]`, `argx[ini]`,
  `argx[env]` for the plain formats, and `argx[jinja2]` / `argx[liquid]` for the templated
  `.j2` and `.liq` variants. `argx[all]` installs all of them plus `panpath`. Previously `.yaml`,
  `.ini` and `.env` raised `ImportError` on a plain install, so three of the five documented
  formats did not work.
- A `CHANGELOG.md` (this file).

### Documentation

- The `@file` defaults section now lists every supported format, the templated `.j2` / `.liq`
  variants, the `.yml` alias, and which extra each format needs.
- The python support statement matches `requires-python = ">=3.9"` and the 3.9-3.14 CI matrix.

## [0.4.5] - 2026-10-08

### Added

- `color` option on `ArgumentParser` for the help message on python 3.14.

## [0.4.4] and earlier

See the git history (`git log --tags --oneline`).
