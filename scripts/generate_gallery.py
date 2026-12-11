# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The 0.7-era gallery is a frozen historical record, not current output.

The gallery verdicts were produced by the retired eight-engine rules on the
complete cases. Those inputs are archived under ``tests/fixtures/legacy_cases``
and are no longer a bundled public inventory. Running the current canonical
profile over them would not reproduce the recorded verdicts, so this script
does not rewrite ``docs/_data/gallery.json``.
"""


def main() -> None:
	"""Explain why the gallery is not regenerated."""
	print(
		"docs/_data/gallery.json is a checked-in 0.7-era record produced by the "
		"retired eight-engine rules. The current canonical profile cannot reproduce "
		"those verdicts, so this script does not regenerate the file. Use the 0.7.0 "
		"release artifacts to reproduce the historical output."
	)


if __name__ == "__main__":
	main()
