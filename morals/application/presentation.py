# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Shared terminal presentation: width, wrapping, tables, and semantic color.

Presentation is deliberately separate from philosophical reasoning. A report
is built once; this module only decides how many columns a human terminal has
and whether restrained ANSI styling is appropriate. JSON is never passed
through here, and Markdown never receives escape sequences.

The width comes from ``COLUMNS`` when it is set and valid, otherwise from the
connected terminal, otherwise from an 80-column fallback. Colors require a
terminal on standard output, no ``NO_COLOR``, ``TERM`` other than ``dumb``, and
no ``--no-color`` flag.
"""

import os
import re
import shutil
import sys
import textwrap
from dataclasses import dataclass, field
from typing import Optional, Sequence, TextIO

MINIMUM_WIDTH = 40
MAXIMUM_WIDTH = 200
DEFAULT_WIDTH = 80

ROLE_CODES = {
	"heading": "1",
	"label": "1",
	"good": "32",
	"bad": "31",
	"neutral": "33",
	"status": "36",
	"warning": "33",
	"error": "31",
	"muted": "2",
}

_CORE_ROLES = {"GOOD": "good", "BAD": "bad", "NEUTRAL": "neutral"}

# The presentation layer emits SGR styling only. Embedded escape sequences from
# other sources are treated as zero-width so they cannot distort wrapping.
_ANSI_PATTERN = re.compile(r"\x1b\[[0-9;]*m")


def terminal_width(stream: Optional[TextIO] = None) -> int:
	"""Return the presentation width for one output stream.

	``COLUMNS`` wins so a caller can request a deterministic width even when
	output is redirected. Without it, a real terminal reports its own size; a
	pipe or a test buffer receives the readable 80-column default.
	"""
	raw_columns = os.environ.get("COLUMNS")
	if raw_columns is not None:
		try:
			columns = int(raw_columns)
		except ValueError:
			columns = 0
		if columns > 0:
			return min(max(columns, MINIMUM_WIDTH), MAXIMUM_WIDTH)
	output = sys.stdout if stream is None else stream
	try:
		if output.isatty():
			columns = shutil.get_terminal_size(fallback=(DEFAULT_WIDTH, 24)).columns
			return min(max(columns, MINIMUM_WIDTH), MAXIMUM_WIDTH)
	except (AttributeError, OSError):
		pass
	return DEFAULT_WIDTH


def color_allowed(stream: Optional[TextIO] = None, no_color: bool = False) -> bool:
	"""Return whether ANSI styling is appropriate for this output stream."""
	if no_color:
		return False
	if os.environ.get("NO_COLOR") is not None:
		return False
	if os.environ.get("TERM", "").lower() == "dumb":
		return False
	output = sys.stdout if stream is None else stream
	try:
		return bool(output.isatty())
	except (AttributeError, OSError):
		return False


def _visible_width(text: str) -> int:
	"""Return the printable width of one line, ignoring ANSI escape sequences."""
	return len(_ANSI_PATTERN.sub("", text))


def _strip_ansi(text: str) -> str:
	"""Return text without SGR escape sequences."""
	return _ANSI_PATTERN.sub("", text)


def _split_whole_style(text: str) -> tuple[str, str, str]:
	"""Split whole-string styling into leading escapes, visible body, and trailing escapes.

	The presentation layer styles a whole label or cell. Preserving that wrapper
	around each wrapped line keeps color while wrapping on visible width. If the
	body itself contains embedded styling, the body is flattened for layout; no
	escape sequence is ever counted as a printable column.
	"""
	if not text.startswith("\x1b[") or not text.endswith("\x1b[0m"):
		# Mixed styling (or a style with a plain suffix): flatten it for layout
		# rather than duplicating a trailing label on every wrapped line.
		return "", _strip_ansi(text), ""
	matches = list(_ANSI_PATTERN.finditer(text))
	first_visible = matches[0].end()
	last_visible = matches[-1].start()
	leading = text[:first_visible]
	trailing = text[last_visible:]
	body = _strip_ansi(text[first_visible:last_visible])
	return leading, body, trailing


@dataclass(frozen=True)
class Presentation:
	"""One rendering context: available width and whether color is allowed."""

	width: int = DEFAULT_WIDTH
	color: bool = False
	_table_cap: int = field(default=48, compare=False)

	def __post_init__(self) -> None:
		if not isinstance(self.width, int) or self.width <= 0:
			raise TypeError("width must be a positive integer")
		if not isinstance(self.color, bool):
			raise TypeError("color must be a boolean")
		if self.width < MINIMUM_WIDTH:
			object.__setattr__(self, "width", MINIMUM_WIDTH)
		elif self.width > MAXIMUM_WIDTH:
			object.__setattr__(self, "width", MAXIMUM_WIDTH)

	def style(self, text: str, role: Optional[str] = None) -> str:
		"""Apply one semantic role, or return the text unchanged."""
		if not self.color or role is None:
			return text
		code = ROLE_CODES.get(role)
		if code is None:
			return text
		return f"\x1b[{code}m{text}\x1b[0m"

	def heading(self, text: str) -> str:
		"""Style a heading."""
		return self.style(text, "heading")

	def heading_lines(self, text: str, width: Optional[int] = None) -> list[str]:
		"""Wrap a heading and style each line without counting escape sequences."""
		return [self.heading(line) for line in self.wrap(text, width=width)]

	def label(self, text: str) -> str:
		"""Style a field label."""
		return self.style(text, "label")

	def core(self, text: str, core: str) -> str:
		"""Style a verdict or projection by its lossy GOOD/BAD/NEUTRAL core."""
		return self.style(text, _CORE_ROLES.get(core))

	def status(self, text: str) -> str:
		"""Style a judgment status."""
		return self.style(text, "status")

	def error(self, text: str) -> str:
		"""Style an error label."""
		return self.style(text, "error")

	def warning(self, text: str) -> str:
		"""Style a warning label."""
		return self.style(text, "warning")

	def wrap(
		self,
		text: str,
		initial: str = "",
		subsequent: Optional[str] = None,
		width: Optional[int] = None,
	) -> list[str]:
		"""Wrap text to the available width, preserving an optional indent.

		The initial and subsequent indents are not counted twice: content wraps
		inside the remaining columns. ANSI escape sequences are zero-width, and a
		whole-string style is reapplied to every wrapped line. Long words are not
		split, because a premise key or URL is more useful intact than visually
		broken.
		"""
		if not isinstance(text, str):
			raise TypeError("text must be a string")
		available = self.width if width is None else max(width, 1)
		if subsequent is None:
			subsequent = " " * _visible_width(initial)
		leading, body, trailing = _split_whole_style(text)
		initial_width = max(available - _visible_width(initial), 1)
		subsequent_width = max(available - _visible_width(subsequent), 1)
		first_lines = textwrap.wrap(
			body,
			width=initial_width,
			break_long_words=False,
			break_on_hyphens=False,
		) or [""]
		lines = [initial + leading + first_lines[0] + trailing]
		if len(first_lines) > 1:
			rest = " ".join(first_lines[1:])
			for line in textwrap.wrap(
				rest,
				width=subsequent_width,
				break_long_words=False,
				break_on_hyphens=False,
			):
				lines.append(subsequent + leading + line + trailing)
		return lines

	def table(
		self,
		headers: Sequence[str],
		rows: Sequence[Sequence[str]],
		cap: Optional[int] = None,
	) -> list[str]:
		"""Render an aligned table, or stacked blocks when it cannot fit.

		Wide terminals get the familiar aligned table. A narrow terminal gets
		one block per row instead of an unreadable horizontal squeeze. Cells are
		never truncated; they wrap or move to another line.
		"""
		if not headers:
			raise ValueError("a table needs at least one header")
		for row in rows:
			if len(row) != len(headers):
				raise ValueError("every table row needs one cell per header")
		column_cap = self._table_cap if cap is None else cap
		natural = [_visible_width(header) for header in headers]
		for row in rows:
			for index, cell in enumerate(row):
				natural[index] = max(natural[index], _visible_width(cell))
		widths = [min(value, column_cap) for value in natural]
		total = sum(widths) + 3 * (len(headers) - 1)
		if total <= self.width:
			return self._aligned_table(headers, rows, widths)
		return self._stacked_table(headers, rows)

	def _cell_lines(self, text: str, width: int) -> list[str]:
		"""Wrap one cell without breaking a premise key or URL.

		The visible body is wrapped, then a whole-cell style is reapplied to each
		line. Column measurement uses visible width, so styling never changes the
		table geometry.
		"""
		if not text:
			return [""]
		leading, body, trailing = _split_whole_style(text)
		lines = textwrap.wrap(
			body,
			width=max(width, 1),
			break_long_words=False,
			break_on_hyphens=False,
		) or [""]
		return [leading + line + trailing for line in lines]

	def _aligned_table(
		self,
		headers: Sequence[str],
		rows: Sequence[Sequence[str]],
		widths: Sequence[int],
	) -> list[str]:
		header_cells = [
			self._cell_lines(header, widths[index]) for index, header in enumerate(headers)
		]
		row_cells = [
			[self._cell_lines(cell, widths[index]) for index, cell in enumerate(row)]
			for row in rows
		]
		column_widths: list[int] = []
		for index in range(len(headers)):
			segments = list(header_cells[index])
			for cells in row_cells:
				segments.extend(cells[index])
			column_widths.append(max(_visible_width(segment) for segment in segments))

		def render_cells(cells: Sequence[list[str]]) -> list[str]:
			height = max(len(cell_lines) for cell_lines in cells)
			rendered: list[str] = []
			for line_index in range(height):
				parts: list[str] = []
				for column_index, cell_lines in enumerate(cells):
					text = cell_lines[line_index] if line_index < len(cell_lines) else ""
					padding = " " * max(column_widths[column_index] - _visible_width(text), 0)
					parts.append(text + padding)
				rendered.append(" | ".join(parts).rstrip())
			return rendered

		lines = render_cells(header_cells)
		lines.append("-+-".join("-" * width for width in column_widths))
		for cells in row_cells:
			lines.extend(render_cells(cells))
		return lines

	def _stacked_table(self, headers: Sequence[str], rows: Sequence[Sequence[str]]) -> list[str]:
		lines: list[str] = []
		for row_index, row in enumerate(rows):
			if row_index:
				lines.append("")
			for index, header in enumerate(headers):
				cell_lines = self._cell_lines(row[index], max(self.width - 2, 1))
				if not cell_lines or cell_lines == [""]:
					continue
				if index == 0:
					lines.extend(self.wrap(row[index], initial="", width=self.width))
					continue
				prefix = f"  {header}: "
				lines.extend(self.wrap(row[index], initial=prefix))
		return lines


def text_presentation(
	output_format: str = "text",
	no_color: bool = False,
	stream: Optional[TextIO] = None,
) -> Presentation:
	"""Build the presentation for one command invocation."""
	return Presentation(
		width=terminal_width(stream),
		color=(output_format == "text" and color_allowed(stream, no_color)),
	)


__all__ = [
	"DEFAULT_WIDTH",
	"MAXIMUM_WIDTH",
	"MINIMUM_WIDTH",
	"Presentation",
	"color_allowed",
	"terminal_width",
	"text_presentation",
]
