# Implicit invariants — `argx`

Scope: `argx` argparse-compatible parser with dotted/namespace arguments, config-file defaults and help formatting. Parser reuse and dotted namespace sync are the subtle areas.

Status legend: **proven** = step-by-step argument from cited lines (plus tests where noted); **argued-only** = argued from cited lines and/or a bounded hypothesis search, not a proof; **counterexample found** = minimized failing case saved as an `xfail` test in `tests/test_invariants.py`; **unverified** = not established.

| ID | Invariant | Location | Status | Opt-relevant | Evidence |
|----|-----------|----------|--------|--------------|----------|
| INV-1 | `format_help()` is re-entrant and restores every action's `help` attribute (including hiding/showing groups) | `argx/parser.py:576-635` | proven | No | Argument: original help values are snapshotted at 587 and restored in `finally` at 633-635; the rendering branch may set `action.help = SUPPRESS` for hidden groups (609-613) or append defaults, both undone by the restore. Passing test `test_format_help_idempotent_preserves_help`. |
| INV-2 | `parse_known_args` is re-entrant on the same parser: repeated parses with the same argv produce equal namespaces, and ClearAppendAction state is reset per parse | `argx/parser.py:269-394 (reset at 302-307)` | proven | No | Argument: at the start of each parse, every `ClearAppendAction` has `received = False` (305-307); `args` is copied to a list (296); dotted namespace defaults are seeded only if absent (354-361) and flat dotted aliases are refreshed from the nested values each parse (365-388). Passing tests `test_parse_reentrant_append` and `test_format_help_idempotent_preserves_help`. |
| INV-3 | Dotted option arguments produce both nested namespace access and a refreshed flat dotted attribute, and a positional argument cannot have a dotted name | `argx/parser.py:435-488, 354-388` | proven | No | Argument: `_add_action` rejects option-less dotted dests with `ValueError` (454-459); dotted optional dests are re-derived from the first option string (462) and grouped under a namespace (464-488). After parse, lines 369-388 walk the nested keys and copy the parsed value onto `parsed_args.<dotted dest>`, replacing argparse's stale default. Passing test `test_dotted_namespace_alias`. |
| INV-4 | `set_defaults_from_configs` sets defaults for matching actions (including nested dotted and subparser actions) and optionally marks them non-required | `argx/parser.py:396-433` | argued-only | No | Argument: loads configs with simpleconf (409), walks actions: flat match sets default and clears required (411-414); dotted path walks config dict and catches KeyError to skip (415-425); subparsers recurse with `conf[name]` (427-433). Note mutating `action.default`/`required` is persistent on the parser; argued-only, existing tests in `tests/test_parser.py` cover config defaults. |
| INV-5 | `add_namespace` rejects duplicate namespace names | `argx/parser.py:517-548` | proven | No | Argument: scans `_action_groups` for an existing `_NamespaceArgumentGroup` with the same `.name` and raises `ValueError` (535-540); otherwise appends a new group (545-547). Argued from code. |

## Details
### INV-1
- Invariant: `format_help()` is re-entrant and restores every action's `help` attribute (including hiding/showing groups)
- Location: `argx/parser.py:576-635`
- Status: **proven**
- Optimization relevance: No
- Evidence: Argument: original help values are snapshotted at 587 and restored in `finally` at 633-635; the rendering branch may set `action.help = SUPPRESS` for hidden groups (609-613) or append defaults, both undone by the restore. Passing test `test_format_help_idempotent_preserves_help`.

### INV-2
- Invariant: `parse_known_args` is re-entrant on the same parser: repeated parses with the same argv produce equal namespaces, and ClearAppendAction state is reset per parse
- Location: `argx/parser.py:269-394 (reset at 302-307)`
- Status: **proven**
- Optimization relevance: No
- Evidence: Argument: at the start of each parse, every `ClearAppendAction` has `received = False` (305-307); `args` is copied to a list (296); dotted namespace defaults are seeded only if absent (354-361) and flat dotted aliases are refreshed from the nested values each parse (365-388). Passing tests `test_parse_reentrant_append` and `test_format_help_idempotent_preserves_help`.

### INV-3
- Invariant: Dotted option arguments produce both nested namespace access and a refreshed flat dotted attribute, and a positional argument cannot have a dotted name
- Location: `argx/parser.py:435-488, 354-388`
- Status: **proven**
- Optimization relevance: No
- Evidence: Argument: `_add_action` rejects option-less dotted dests with `ValueError` (454-459); dotted optional dests are re-derived from the first option string (462) and grouped under a namespace (464-488). After parse, lines 369-388 walk the nested keys and copy the parsed value onto `parsed_args.<dotted dest>`, replacing argparse's stale default. Passing test `test_dotted_namespace_alias`.

### INV-4
- Invariant: `set_defaults_from_configs` sets defaults for matching actions (including nested dotted and subparser actions) and optionally marks them non-required
- Location: `argx/parser.py:396-433`
- Status: **argued-only**
- Optimization relevance: No
- Evidence: Argument: loads configs with simpleconf (409), walks actions: flat match sets default and clears required (411-414); dotted path walks config dict and catches KeyError to skip (415-425); subparsers recurse with `conf[name]` (427-433). Note mutating `action.default`/`required` is persistent on the parser; argued-only, existing tests in `tests/test_parser.py` cover config defaults.

### INV-5
- Invariant: `add_namespace` rejects duplicate namespace names
- Location: `argx/parser.py:517-548`
- Status: **proven**
- Optimization relevance: No
- Evidence: Argument: scans `_action_groups` for an existing `_NamespaceArgumentGroup` with the same `.name` and raises `ValueError` (535-540); otherwise appends a new group (545-547). Argued from code.
