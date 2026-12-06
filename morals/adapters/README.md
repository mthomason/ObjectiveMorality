# Adapters

Plumbing that the philosophy does not need to know about.

## `serialization.py`

`MoralContextManager` saves and loads a context by name in a data directory. The
file-level helpers are also public:

```python
from morals import context_from_json, context_to_json
```

These replace the removed `MoralContext.from_json` and `MoralContext.to_json` methods.
The JSON field names and file format are unchanged. `MoralContext.to_dict` and
`from_dict` remain on the context because the guardrail embeds premises in the audit
record.

## `revision.py`

`engine_revision()` is a SHA-256 digest over every module that can change a verdict:
all of `philosophy/` plus `adapters/serialization.py`. Provider policy, the revision
module itself, and the CLI are excluded. `tests/test_revision.py` fails if a new
philosophy module is not listed, so adding an engine cannot silently leave the
revision unchanged.

The revision changes when files move, because the digest includes each file's path.
Historical audit records keep their recorded revision; replay reports a mismatch
rather than rewriting them.
