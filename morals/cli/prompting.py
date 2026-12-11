#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Terminal prompting for the interactive authoring flow.

Questionary provides the enhanced experience. It is an optional dependency, so
this module imports it lazily and falls back to a numbered menu whenever it is
missing or standard input is not a terminal. Neither path implements a
questionnaire of its own; both present the choices and values the authoring
session and guidance modules produce.

The fallback is deliberately plain: numbered choices, printed descriptions,
and a small set of keywords. It is a usable interface, not a degraded error
screen.
"""

import sys
import textwrap
from dataclasses import dataclass
from typing import Any, Optional, Protocol, Sequence

MISSING_QUESTIONARY_MESSAGE = (
	"The enhanced interactive experience needs the optional 'interactive' extra.\n"
	"Install it with: python3 -m pip install 'objective-morality[interactive]'\n"
	"Continuing with the numbered-menu fallback."
)

NON_TTY_MESSAGE = "Standard input is not a terminal; using the numbered-menu fallback."


class InteractiveCancelled(Exception):
	"""The user cancelled the session or the terminal closed."""


@dataclass(frozen=True)
class Choice:
	"""One selectable value with a short explanation."""

	value: str
	label: str
	description: str = ""

	def __post_init__(self) -> None:
		if not isinstance(self.value, str) or not self.value:
			raise TypeError("value must be a non-empty string")
		if not isinstance(self.label, str) or not self.label:
			raise TypeError("label must be a non-empty string")
		if not isinstance(self.description, str):
			raise TypeError("description must be a string")


class Prompter(Protocol):
	"""The terminal operations the authoring flow needs."""

	def notify(self, text: str = "") -> None:
		"""Print one line or one block of text."""
		...

	def select(
		self,
		message: str,
		choices: Sequence[Choice],
		*,
		default: Optional[str] = None,
		instruction: Optional[str] = None,
	) -> str:
		"""Ask for one choice and return its value."""
		...

	def checkbox(
		self,
		message: str,
		choices: Sequence[Choice],
		*,
		checked: Sequence[str] = (),
		instruction: Optional[str] = None,
	) -> list[str]:
		"""Ask for any number of choices and return their values."""
		...

	def text(
		self,
		message: str,
		*,
		default: str = "",
		instruction: Optional[str] = None,
	) -> str:
		"""Ask for free text; an empty answer is returned as an empty string."""
		...

	def integer(
		self,
		message: str,
		*,
		default: Optional[int] = None,
		minimum: Optional[int] = None,
		maximum: Optional[int] = None,
		allowed: Optional[Sequence[int]] = None,
		instruction: Optional[str] = None,
	) -> Optional[int]:
		"""Ask for a whole number; an empty answer returns None."""
		...

	def confirm(self, message: str, *, default: bool = True) -> bool:
		"""Ask a yes-or-no question."""
		...


def questionary_importable() -> bool:
	"""Return whether the optional questionary package can be imported."""
	try:
		import questionary  # noqa: F401
	except ImportError:
		return False
	return True


def build_prompter(force_plain: bool = False) -> Prompter:
	"""Return the enhanced prompter when usable, or the numbered fallback."""
	if force_plain:
		return PlainPrompter()
	if not questionary_importable():
		print(MISSING_QUESTIONARY_MESSAGE, file=sys.stderr)
		return PlainPrompter()
	if not sys.stdin.isatty():
		print(NON_TTY_MESSAGE, file=sys.stderr)
		return PlainPrompter()
	return QuestionaryPrompter()


class PlainPrompter:
	"""A numbered-menu prompt implementation with no third-party dependency."""

	arrow_key_navigation = False

	def __init__(self) -> None:
		self._line = 0

	def notify(self, text: str = "") -> None:
		if text:
			print(text)
		else:
			print()

	def _read(self, prompt: str) -> str:
		try:
			return input(prompt)
		except (EOFError, KeyboardInterrupt):
			raise InteractiveCancelled() from None

	def _print_choices(self, choices: Sequence[Choice]) -> None:
		for index, choice in enumerate(choices, start=1):
			print(f"  {index}. {choice.label}")
			if choice.description:
				for line in textwrap.wrap(choice.description, width=88):
					print(f"     {line}")

	def select(
		self,
		message: str,
		choices: Sequence[Choice],
		*,
		default: Optional[str] = None,
		instruction: Optional[str] = None,
	) -> str:
		if not choices:
			raise ValueError("select needs at least one choice")
		self.notify()
		self.notify(message)
		self._print_choices(choices)
		if instruction:
			print(f"  {instruction}")
		default_index = None
		for index, choice in enumerate(choices, start=1):
			if choice.value == default:
				default_index = index
				break
		default_hint = f", Enter for {default_index}" if default_index is not None else ""
		while True:
			raw = self._read(f"Choose a number (1-{len(choices)}{default_hint}): ").strip()
			if not raw and default_index is not None:
				return choices[default_index - 1].value
			try:
				number = int(raw)
			except ValueError:
				print("  Please enter a number from the list.")
				continue
			if 1 <= number <= len(choices):
				return choices[number - 1].value
			print("  That number is not in the list.")

	def checkbox(
		self,
		message: str,
		choices: Sequence[Choice],
		*,
		checked: Sequence[str] = (),
		instruction: Optional[str] = None,
	) -> list[str]:
		if not choices:
			raise ValueError("checkbox needs at least one choice")
		selected = {choice.value for choice in choices if choice.value in set(checked)}
		self.notify()
		self.notify(message)
		self._print_choices(choices)
		self.notify()
		print(
			"  Enter numbers separated by spaces or commas to toggle them. "
			"'done' finishes, 'all' selects every choice, 'none' clears them."
		)
		if instruction:
			print(f"  {instruction}")
		while True:
			current = ", ".join(
				str(index)
				for index, choice in enumerate(choices, start=1)
				if choice.value in selected
			)
			print(f"  Selected: {current or 'none'}")
			raw = self._read("Toggle numbers or type 'done': ").strip().lower()
			if raw == "done":
				return [choice.value for choice in choices if choice.value in selected]
			if raw == "all":
				selected = {choice.value for choice in choices}
				continue
			if raw == "none":
				selected = set()
				continue
			if not raw:
				continue
			numbers = _parse_number_list(raw, len(choices))
			if numbers is None:
				print("  Please enter numbers from the list, 'all', 'none', or 'done'.")
				continue
			for number in numbers:
				value = choices[number - 1].value
				if value in selected:
					selected.remove(value)
				else:
					selected.add(value)

	def text(
		self,
		message: str,
		*,
		default: str = "",
		instruction: Optional[str] = None,
	) -> str:
		self.notify()
		self.notify(message)
		if instruction:
			print(f"  {instruction}")
		default_hint = f" [{default}]" if default else ""
		while True:
			raw = self._read(f"Enter text{default_hint}: ")
			if raw == "" and default:
				return default
			return raw

	def integer(
		self,
		message: str,
		*,
		default: Optional[int] = None,
		minimum: Optional[int] = None,
		maximum: Optional[int] = None,
		allowed: Optional[Sequence[int]] = None,
		instruction: Optional[str] = None,
	) -> Optional[int]:
		self.notify()
		self.notify(message)
		if instruction:
			print(f"  {instruction}")
		if allowed is not None:
			print(f"  Allowed values: {', '.join(str(value) for value in allowed)}")
		elif minimum is not None or maximum is not None:
			lower = "any" if minimum is None else str(minimum)
			upper = "any" if maximum is None else str(maximum)
			print(f"  Allowed range: {lower} to {upper}")
		print("  Leave the line empty to skip this question.")
		default_hint = f" [{default}]" if default is not None else ""
		while True:
			raw = self._read(f"Enter a whole number{default_hint}: ").strip()
			if raw == "" and default is not None:
				return default
			if raw == "":
				return None
			error = validate_integer_text(raw, minimum, maximum, allowed)
			if error is not None:
				print(f"  {error}")
				continue
			return int(raw)

	def confirm(self, message: str, *, default: bool = True) -> bool:
		hint = " [Y/n]" if default else " [y/N]"
		while True:
			raw = self._read(f"{message}{hint}: ").strip().lower()
			if raw == "":
				return default
			if raw in ("y", "yes"):
				return True
			if raw in ("n", "no"):
				return False
			print("  Please answer yes or no.")


def _parse_number_list(raw: str, count: int) -> Optional[list[int]]:
	"""Parse '1 2,4-6' into zero-index-safe option numbers, or None when invalid."""
	numbers: list[int] = []
	for token in raw.replace(",", " ").split():
		if "-" in token:
			start_text, separator, end_text = token.partition("-")
			if not separator or not start_text.isdigit() or not end_text.isdigit():
				return None
			start = int(start_text)
			end = int(end_text)
			if start > end or start < 1 or end > count:
				return None
			numbers.extend(range(start, end + 1))
			continue
		if not token.isdigit():
			return None
		number = int(token)
		if number < 1 or number > count:
			return None
		numbers.append(number)
	return numbers


def validate_integer_text(
	raw: str,
	minimum: Optional[int],
	maximum: Optional[int],
	allowed: Optional[Sequence[int]],
) -> Optional[str]:
	"""Return an error message for an invalid integer answer, or None."""
	text = raw.strip()
	if not text:
		return None
	if text[0] in "+-":
		digits = text[1:]
	else:
		digits = text
	if not digits.isdigit():
		return "Enter a whole number, such as -2, 0, or 12."
	try:
		value = int(text)
	except ValueError:
		return "That number is too large to read."
	if allowed is not None and value not in allowed:
		options = ", ".join(str(item) for item in allowed)
		return f"Choose one of the allowed values: {options}."
	if minimum is not None and value < minimum:
		return f"The number must be at least {minimum}."
	if maximum is not None and value > maximum:
		return f"The number must be at most {maximum}."
	return None


class QuestionaryPrompter:
	"""The enhanced prompt implementation backed by optional questionary."""

	arrow_key_navigation = True

	SHORT_LIST_LIMIT = 12

	def __init__(self) -> None:
		import questionary
		from prompt_toolkit.styles import Style

		self._questionary = questionary
		self._style = Style(
			[
				("qmark", "fg:#5f87af bold"),
				("question", "bold"),
				("answer", "fg:#5f87af bold"),
				("pointer", "fg:#5f87af bold"),
				("highlighted", "fg:#5f87af bold"),
				("selected", "fg:#5f87af"),
				("separator", "fg:#6c6c6c"),
				("instruction", "fg:#6c6c6c"),
				("disabled", "fg:#6c6c6c italic"),
			]
		)

	def notify(self, text: str = "") -> None:
		if text:
			print(text)
		else:
			print()

	def _ask(self, question: Any) -> Any:
		try:
			answer = question.ask()
		except (EOFError, KeyboardInterrupt):
			raise InteractiveCancelled() from None
		if answer is None:
			raise InteractiveCancelled()
		return answer

	def _to_choice(self, choice: Choice, checked: bool = False) -> Any:
		return self._questionary.Choice(
			title=choice.label,
			value=choice.value,
			description=choice.description or None,
			checked=checked,
		)

	def select(
		self,
		message: str,
		choices: Sequence[Choice],
		*,
		default: Optional[str] = None,
		instruction: Optional[str] = None,
	) -> str:
		if not choices:
			raise ValueError("select needs at least one choice")
		question = self._questionary.select(
			message,
			choices=[self._to_choice(choice) for choice in choices],
			default=default,
			style=self._style,
			instruction=instruction,
			show_description=True,
			use_search_filter=len(choices) > self.SHORT_LIST_LIMIT,
		)
		return str(self._ask(question))

	def checkbox(
		self,
		message: str,
		choices: Sequence[Choice],
		*,
		checked: Sequence[str] = (),
		instruction: Optional[str] = None,
	) -> list[str]:
		if not choices:
			raise ValueError("checkbox needs at least one choice")
		checked_values = set(checked)
		question = self._questionary.checkbox(
			message,
			choices=[
				self._to_choice(choice, checked=choice.value in checked_values)
				for choice in choices
			],
			style=self._style,
			instruction=instruction,
			show_description=True,
			use_search_filter=len(choices) > self.SHORT_LIST_LIMIT,
		)
		return [str(value) for value in self._ask(question)]

	def text(
		self,
		message: str,
		*,
		default: str = "",
		instruction: Optional[str] = None,
	) -> str:
		question = self._questionary.text(
			message,
			default=default,
			style=self._style,
			instruction=instruction,
		)
		return str(self._ask(question))

	def integer(
		self,
		message: str,
		*,
		default: Optional[int] = None,
		minimum: Optional[int] = None,
		maximum: Optional[int] = None,
		allowed: Optional[Sequence[int]] = None,
		instruction: Optional[str] = None,
	) -> Optional[int]:
		def validate(raw: str) -> object:
			error = validate_integer_text(raw, minimum, maximum, allowed)
			if error is not None:
				return error
			return True

		question = self._questionary.text(
			message,
			default="" if default is None else str(default),
			validate=validate,
			style=self._style,
			instruction=instruction,
		)
		raw = str(self._ask(question)).strip()
		if raw == "":
			return None
		return int(raw)

	def confirm(self, message: str, *, default: bool = True) -> bool:
		question = self._questionary.confirm(
			message,
			default=default,
			style=self._style,
		)
		return bool(self._ask(question))


__all__ = [
	"Choice",
	"InteractiveCancelled",
	"MISSING_QUESTIONARY_MESSAGE",
	"NON_TTY_MESSAGE",
	"PlainPrompter",
	"Prompter",
	"QuestionaryPrompter",
	"build_prompter",
	"questionary_importable",
	"validate_integer_text",
]
