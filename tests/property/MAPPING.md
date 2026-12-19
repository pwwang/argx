# Property-test mapping for argx

- Repo: argx
- Branch: property-tests
- Base: origin/master
- Run command: `/home/pwwang/github/argx/.venv/bin/python -m pytest tests/property -p no:cacheprovider -o addopts="" -q`
- Test count: 13

## Per-test invariants

### `tests/property/test_dotted_alias.py::test_flat_dotted_alias_mirrors_nested_value`

- Invariant: Every dotted option dest keeps a flat namespace alias whose value equals (and for mutable containers is) the parsed nested value, including defaults and overrides.
- Primary fix: `70b67dda4b21df3cad3a56c326d28f8f4a7b5052` (fix: keep flat dotted aliases and give them the parsed value)
- Pre-fix commit: `e0422e9a0c2c80199da32cf35a919d46b890aa9a`
- Pre-fix buggy behaviour the test should expose: 0.4.6 deleted flat dotted aliases after parsing, so reading or deleting vars(args)['foo.bar'] / getattr(args, 'foo.bar') raised AttributeError; an earlier variant left the stale default in the flat key.
- Related commits: `70b67dda4b21df3cad3a56c326d28f8f4a7b5052`

### `tests/property/test_dotted_alias.py::test_dotted_namespace_preserves_hyphenated_keys`

- Invariant: Dotted namespace option names preserve the exact spelling of hyphenated (and non-identifier) key segments, with no underscore-transformed phantom keys.
- Primary fix: `5f3b076757239bbfa55460352ccb4a692a72fcaa` (🐛 Fix keys with dash (-) being transformed for namespace actions)
- Pre-fix commit: `b5b5c519b9f6123ead8b473e50cf58c0df083cc8`
- Pre-fix buggy behaviour the test should expose: argparse-derived dests replaced '-' with '_' before the dotted split, so --a-b.c-d created ns.a_b.c_d instead of ns.<a-b>.<c-d>.
- Related commits: `5f3b076757239bbfa55460352ccb4a692a72fcaa`

### `tests/property/test_config_defaults.py::test_fromfile_non_python_config_applies_defaults`

- Invariant: Loading defaults from any non-Python @config file applies matching values to required actions and makes them optional, including nested dotted keys.
- Primary fix: `c3b2ccfda3f3c3ea428fc92c58223e46462bdc22` (style: fix type issues)
- Pre-fix commit: `3c467b9eade86c6904b46e1fbea6e06f999e8b19`
- Pre-fix buggy behaviour the test should expose: For files not ending in .py, conf was never assigned before set_defaults_from_configs(conf), raising UnboundLocalError instead of loading defaults.
- Related commits: `c3b2ccfda3f3c3ea428fc92c58223e46462bdc22`

### `tests/property/test_pre_parse_hook.py::test_pre_parse_hook_is_public_and_swappable`

- Invariant: The pre_parse hook is exposed under its documented public attribute and the currently assigned hook governs each parse; returning None leaves arguments unchanged.
- Primary fix: `fd999224cb0e187d569b81f7a338a943769da647` (✏️ Fix typo for pre_parse attribute)
- Pre-fix commit: `da6764b9088ef02ec018cc58d2c8f38ad5239914`
- Pre-fix buggy behaviour the test should expose: The constructor stored the hook on the typo attribute prep_parse, so parser.pre_parse was missing and assigning a new pre_parse hook had no effect.
- Related commits: `fd999224cb0e187d569b81f7a338a943769da647`

### `tests/property/test_usage_prefix.py::test_usage_prefix_is_not_corrupted`

- Invariant: Usage formatting leaves an empty prefix unstyled and identical to argparse, and capitalizes/stylizes only the implicit "usage" prefix.
- Primary fix: `60b5fe7fea5545839896a5c55b49dded58b26ab1` (🐛 Fix prefix formatting in usage)
- Pre-fix commit: `23c28f53eb39d1a2387532048c69debe67f6555b`
- Pre-fix buggy behaviour the test should expose: An empty prefix string was treated as falsy and sliced using the "usage" prefix length, wrapping the first five characters in ANSI styling instead of leaving the usage text unstyled.
- Related commits: `60b5fe7fea5545839896a5c55b49dded58b26ab1`

### `tests/property/test_help_formatting.py::test_help_formatting_is_pure_and_honors_markers`

- Invariant: Rendering help in any plus-mode sequence is history-independent and restores every action.help unchanged, while [nodefault] suppresses defaults and hidden groups appear only in plus mode.
- Primary fix: `01fbaa6481d7d91691daba0ab8e649249ae25ad1` (fix: correct silently wrong values, help-render state, README alignment, and version drift (#1))
- Pre-fix commit: `35cb286c0f96fbdac72ae7cf96f739ec53ff8d91`
- Pre-fix buggy behaviour the test should expose: format_help mutated action.help (appending defaults, stripping markers, setting SUPPRESS for hidden groups) without restoring it, and [nodefault] was stripped after defaults were appended, leaking defaults and markers across renders.
- Related commits: `01fbaa6481d7d91691daba0ab8e649249ae25ad1`

### `tests/property/test_help_formatting.py::test_color_option_controls_ansi_in_help`

- Invariant: ArgumentParser honors its color flag in rendered help: escape sequences are present if and only if color is True.
- Primary fix: `01fbaa6481d7d91691daba0ab8e649249ae25ad1` (fix: correct silently wrong values, help-render state, README alignment, and version drift (#1))
- Pre-fix commit: `35cb286c0f96fbdac72ae7cf96f739ec53ff8d91`
- Pre-fix buggy behaviour the test should expose: Before the color option existed the keyword was rejected; after it was added, help rendering hardcoded ANSI escapes and still emitted them when color=False.
- Related commits: `f967e74b10120c423eb141891515727086c9ca0c`, `01fbaa6481d7d91691daba0ab8e649249ae25ad1`

### `tests/property/test_help_formatting.py::test_add_help_option_names_are_normalized`

- Invariant: Each add_help token, bare or already prefixed, normalizes to one short dash for a single-letter name and two for longer names, preserving "+" suffixes and order.
- Primary fix: `01fbaa6481d7d91691daba0ab8e649249ae25ad1` (fix: correct silently wrong values, help-render state, README alignment, and version drift (#1))
- Pre-fix commit: `35cb286c0f96fbdac72ae7cf96f739ec53ff8d91`
- Pre-fix buggy behaviour the test should expose: Already-prefixed tokens were prefixed again and per-token prefix selection was inconsistent, producing options such as "---h" or "----help" instead of "-h"/"--help".
- Related commits: `328139eb76c48e68971c175cce308aea5c173699`, `01fbaa6481d7d91691daba0ab8e649249ae25ad1`

### `tests/property/test_parsing_properties.py::test_boolean_flag_actions_have_argparse_defaults`

- Invariant: store_true defaults to False and store_false to True when absent, while explicit defaults (including None) and the const value on presence match argparse semantics.
- Primary fix: `01fbaa6481d7d91691daba0ab8e649249ae25ad1` (fix: correct silently wrong values, help-render state, README alignment, and version drift (#1))
- Pre-fix commit: `35cb286c0f96fbdac72ae7cf96f739ec53ff8d91`
- Pre-fix buggy behaviour the test should expose: argx's flag actions inherited no default, so an absent store_true/store_false option parsed to None instead of False/True.
- Related commits: `01fbaa6481d7d91691daba0ab8e649249ae25ad1`

### `tests/property/test_parsing_properties.py::test_dotted_positional_rejected_with_clear_error`

- Invariant: A positional argument whose name contains "." raises a descriptive ValueError mentioning the name and optional form, while plain positionals and dotted optionals still parse.
- Primary fix: `01fbaa6481d7d91691daba0ab8e649249ae25ad1` (fix: correct silently wrong values, help-render state, README alignment, and version drift (#1))
- Pre-fix commit: `35cb286c0f96fbdac72ae7cf96f739ec53ff8d91`
- Pre-fix buggy behaviour the test should expose: Dotted positional names entered the namespace branch and indexed an empty option_strings list, leaking IndexError instead of a clear ValueError.
- Related commits: `01fbaa6481d7d91691daba0ab8e649249ae25ad1`

### `tests/property/test_parsing_properties.py::test_reused_parser_matches_fresh_parser_for_clear_actions`

- Invariant: A parser reused across several parse_args calls yields the same results as a fresh parser for clear_append and clear_extend actions, always dropping the default on the first occurrence per parse.
- Primary fix: `01fbaa6481d7d91691daba0ab8e649249ae25ad1` (fix: correct silently wrong values, help-render state, README alignment, and version drift (#1))
- Pre-fix commit: `35cb286c0f96fbdac72ae7cf96f739ec53ff8d91`
- Pre-fix buggy behaviour the test should expose: The ClearAppend/ClearExtend received flag was never reset between parses, so the second and later parses copied and kept the action default.
- Related commits: `01fbaa6481d7d91691daba0ab8e649249ae25ad1`

### `tests/property/test_parsing_properties.py::test_namespace_action_rejects_malformed_payloads_cleanly`

- Invariant: The namespace action spreads valid JSON dict payloads into the namespace and rejects non-dict JSON or non-string values via parser.error (SystemExit), never raw TypeError/UnboundLocalError.
- Primary fix: `8ad19a35d75cf04091d60f40c4ec7f9affced1dd` (style: fix type annotations)
- Pre-fix commit: `d050db0652d17e5064055d8c7202b40c8da4eb29`
- Pre-fix buggy behaviour the test should expose: Non-string values reached json.loads and raised TypeError before the isinstance guard, and the early guard left parsed unbound so malformed payloads raised UnboundLocalError instead of SystemExit.
- Related commits: `3c467b9eade86c6904b46e1fbea6e06f999e8b19`, `8ad19a35d75cf04091d60f40c4ec7f9affced1dd`

### `tests/property/test_public_api.py::test_public_exports_are_explicit_and_complete`

- Invariant: The package defines an explicit unique __all__ whose names all resolve and exactly match the names exported by "from argx import *".
- Primary fix: `8ad19a35d75cf04091d60f40c4ec7f9affced1dd` (style: fix type annotations)
- Pre-fix commit: `d050db0652d17e5064055d8c7202b40c8da4eb29`
- Pre-fix buggy behaviour the test should expose: argx had no __all__, so star import exported incidental module bindings and there was no declared public export list.
- Related commits: `8ad19a35d75cf04091d60f40c4ec7f9affced1dd`

## Per-commit mapping

| sha | date | module | subject | test or reason |
| --- | --- | --- | --- | --- |
| 70b67dda4b21df3cad3a56c326d28f8f4a7b5052 | 2026-12-05 | argx/parser.py | fix: keep flat dotted aliases and give them the parsed value | `tests/property/test_dotted_alias.py::test_flat_dotted_alias_mirrors_nested_value` |
| 8582ab1ea512347ca2a2623f7156560f2fbd14bd | 2026-11-28 | - | chore: enable mypy strict and fix all 32 issues it reported (#3) | typing/lint/style only - no runtime change (mypy strict annotations and type-ignore cleanups; commit body records unchanged behaviour probes) |
| 1da0277a5744d991822a3759b784af984e252597 | 2026-11-28 | - | chore: tighten mypy, add a changelog, correct the python support line (#2) | typing/lint/style only - no runtime change (stricter mypy annotations, redundant type-ignore removals, declaration-only class attributes) |
| 01fbaa6481d7d91691daba0ab8e649249ae25ad1 | 2026-11-28 | argx/parser.py | fix: correct silently wrong values, help-render state, README alignment, and version drift (#1) | `tests/property/test_help_formatting.py::test_help_formatting_is_pure_and_honors_markers` |
| f967e74b10120c423eb141891515727086c9ca0c | 2026-10-08 | argx/parser.py | fix: add color option to ArgumentParser for help message for python 3.14 | `tests/property/test_help_formatting.py::test_color_option_controls_ansi_in_help` |
| 8ad19a35d75cf04091d60f40c4ec7f9affced1dd | 2026-04-16 | argx/__init__.py | style: fix type annotations | `tests/property/test_public_api.py::test_public_exports_are_explicit_and_complete` |
| 3af3d7c808d301bc1f7f9d0a6304f704b02d52b1 | 2025-12-29 | - | fix: update dependency installation to include all extras for poetry | CI workflow and lockfile only (poetry extras install) - no package runtime change |
| 328139eb76c48e68971c175cce308aea5c173699 | 2025-02-06 | argx/parser.py | fix: improve help option formatting in ArgumentParser | `tests/property/test_help_formatting.py::test_add_help_option_names_are_normalized` |
| c3b2ccfda3f3c3ea428fc92c58223e46462bdc22 | 2024-08-10 | argx/parser.py | style: fix type issues | `tests/property/test_config_defaults.py::test_fromfile_non_python_config_applies_defaults` |
| 3c467b9eade86c6904b46e1fbea6e06f999e8b19 | 2024-08-10 | argx/action.py | style: fix typing annotations | `tests/property/test_parsing_properties.py::test_namespace_action_rejects_malformed_payloads_cleanly` |
| 5f3b076757239bbfa55460352ccb4a692a72fcaa | 2023-10-05 | argx/parser.py | 🐛 Fix keys with dash (-) being transformed for namespace actions | `tests/property/test_dotted_alias.py::test_dotted_namespace_preserves_hyphenated_keys` |
| 60b5fe7fea5545839896a5c55b49dded58b26ab1 | 2023-02-28 | argx/formatter.py | 🐛 Fix prefix formatting in usage | `tests/property/test_usage_prefix.py::test_usage_prefix_is_not_corrupted` |
| fd999224cb0e187d569b81f7a338a943769da647 | 2023-02-28 | argx/parser.py | ✏️ Fix typo for pre_parse attribute | `tests/property/test_pre_parse_hook.py::test_pre_parse_hook_is_public_and_swappable` |
| 7456d274a6958393b3dfccb29374462e68377f4f | 2023-02-18 | argparse_charged/action.py | 🐛 Fix backward compatibility | Python <3.9 compatibility only in the legacy argparse_charged package (optional extend/exit_on_error fallbacks); the package was later renamed to argx and the supported runtime is Python 3.9+ |

## New bugs discovered

While writing these tests a bug in the current code was found and is documented with a minimal reproducer in `tests/property/NEW_BUGS.md`; library code was not patched here:

- `color=False` does not suppress ANSI styling in `format_usage`

## Pre-fix verification (parent run)

Each test's `pre_fix_commit` was checked out in a temporary git worktree, `tests/property/` was copied there, and the test was run with the repository venv (`PYTHONPATH=<worktree>`). "failed" = an assertion failed on pre-fix code; "errored" = collection/import error because a symbol or API used by the test did not exist yet at the pre-fix commit. Raw results: `tests/property/verification.json`.

| test nodeid | pre-fix commit | result at pre-fix | observed |
|---|---|---|---|
| `tests/property/test_dotted_alias.py::test_flat_dotted_alias_mirrors_nested_value` | `e0422e9a0c2c80199da32cf35a919d46b890aa9a` | failed (assertion) at pre-fix | E       segs_b=['a-c', 'aλ-c'], |
| `tests/property/test_dotted_alias.py::test_dotted_namespace_preserves_hyphenated_keys` | `b5b5c519b9f6123ead8b473e50cf58c0df083cc8` | failed (assertion) at pre-fix | E   Failing test case: test_dotted_namespace_preserves_hyphenated_keys( |
| `tests/property/test_config_defaults.py::test_fromfile_non_python_config_applies_defaults` | `3c467b9eade86c6904b46e1fbea6e06f999e8b19` | failed (assertion) at pre-fix | E       # The test always failed when commented parts were varied together. |
| `tests/property/test_pre_parse_hook.py::test_pre_parse_hook_is_public_and_swappable` | `da6764b9088ef02ec018cc58d2c8f38ad5239914` | failed (assertion) at pre-fix | E   Failing test case: test_pre_parse_hook_is_public_and_swappable( |
| `tests/property/test_usage_prefix.py::test_usage_prefix_is_not_corrupted` | `23c28f53eb39d1a2387532048c69debe67f6555b` | failed (assertion) at pre-fix | E   Failing test case: test_usage_prefix_is_not_corrupted( |
| `tests/property/test_help_formatting.py::test_help_formatting_is_pure_and_honors_markers` | `35cb286c0f96fbdac72ae7cf96f739ec53ff8d91` | failed (assertion) at pre-fix | E   assert False |
| `tests/property/test_help_formatting.py::test_color_option_controls_ansi_in_help` | `35cb286c0f96fbdac72ae7cf96f739ec53ff8d91` | failed (assertion) at pre-fix | E       # The test always failed when commented parts were varied together. |
| `tests/property/test_help_formatting.py::test_add_help_option_names_are_normalized` | `35cb286c0f96fbdac72ae7cf96f739ec53ff8d91` | failed (assertion) at pre-fix | E     At index 0 diff: '---a' != '-a' |
| `tests/property/test_parsing_properties.py::test_boolean_flag_actions_have_argparse_defaults` | `35cb286c0f96fbdac72ae7cf96f739ec53ff8d91` | failed (assertion) at pre-fix | E       case=([('f0', 'store_true', 'absent', None)], [False]), |
| `tests/property/test_parsing_properties.py::test_dotted_positional_rejected_with_clear_error` | `35cb286c0f96fbdac72ae7cf96f739ec53ff8d91` | failed (assertion) at pre-fix | E   IndexError: list index out of range |
| `tests/property/test_parsing_properties.py::test_reused_parser_matches_fresh_parser_for_clear_actions` | `35cb286c0f96fbdac72ae7cf96f739ec53ff8d91` | failed (assertion) at pre-fix | E     Use -v to get more diff |
| `tests/property/test_parsing_properties.py::test_namespace_action_rejects_malformed_payloads_cleanly` | `d050db0652d17e5064055d8c7202b40c8da4eb29` | failed (assertion) at pre-fix | 1 failed in 2.25s |
| `tests/property/test_public_api.py::test_public_exports_are_explicit_and_complete` | `d050db0652d17e5064055d8c7202b40c8da4eb29` | failed (assertion) at pre-fix | assert hasattr(argx, "__all__") |

Summary: 13 mapped tests; failed (assertion): 13.
