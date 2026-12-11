# Command line

`main.py` is the one-shot CLI: `demo`, `run`, `analyze`, `validate`, `new`, `compare`,
`sweep`, `batch`, `schema`, `replay`, `engines`, and `cases`. It parses arguments, resolves
inputs, and dispatches to small command functions; the evaluation, validation, document
construction, and JSON work live in the other layers.

Bare `python3 -m morals` and bare `morals` print help. `demo.py` is the original nine-case
demonstration, run explicitly:

```sh
python3 -m morals demo
morals demo
```

`render.py` turns a result dictionary into the human-readable demo output. It contains
no evaluation logic. The nine cases stay in the demo so the original educational
examples remain side by side with their comments.

`reporting.py` turns already-built documents into text, Markdown, or JSON for the CLI.
It contains no evaluation logic either.

`file_safety.py` holds the fail-closed path existence and identity checks shared by the
noninteractive and interactive write paths. An unknown filesystem result is refused, never
treated as permission to overwrite.

The CLI depends inward on `application/`, `adapters/`, `data/`, and `philosophy/`.
Nothing in those layers imports the CLI.
