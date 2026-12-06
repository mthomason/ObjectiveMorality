# Command line

`demo.py` is today's nine-case demonstration, run by either:

```sh
python3 -m morals
morals
```

`render.py` turns a result dictionary into the human-readable comparison. It contains
no evaluation logic. The nine cases stay in the demo so the original educational
examples remain side by side with their comments.

A future one-shot CLI belongs in this folder and should reuse the `application/`
layer rather than duplicating policy. It is not implemented yet.

The CLI depends inward on `application/`, `adapters/`, and `philosophy/`. Nothing in
those layers imports the CLI.
