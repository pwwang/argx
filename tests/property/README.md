# Property tests for argx

Property tests derived from historical argx fixes: dotted aliases, hyphenated
keys, config defaults, pre_parse hooks, help rendering/color, add_help names,
boolean flag defaults, parser reuse, namespace payloads, usage prefixes, exports.

Run from the worktree root:

```
/home/pwwang/github/argx/.venv/bin/python -m pytest tests/property -p no:cacheprovider -o addopts="" -q
```

Hypothesis tests use `@settings(max_examples=40, deadline=None, database=None)`
(30-35 for smaller spaces); they are offline, deterministic and use tmp_path.
