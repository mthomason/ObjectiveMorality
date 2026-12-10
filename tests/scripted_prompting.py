# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""A deterministic in-process prompter for interactive CLI tests.

The script is a sequence of answers in prompt order. An item may be a plain
answer, a callable that receives the message and choices, or an exception to
raise. The helper records every prompt so a test can assert what was asked.
"""

from typing import Any, Callable, Optional, Sequence, Union

from morals.cli.prompting import Choice, Prompter

ScriptItem = Union[object, Callable[[str, Sequence[Choice]], object], Exception]


class ScriptedPrompter(Prompter):
	"""Answer prompts from a fixed script and record the conversation."""

	def __init__(self, script: Sequence[ScriptItem]) -> None:
		self.script: list[ScriptItem] = list(script)
		self.prompts: list[str] = []
		self.notices: list[str] = []
		self.select_defaults: list[Optional[str]] = []
		self.select_choice_values: list[tuple[str, ...]] = []
		self.text_defaults: list[str] = []
		self.checkbox_checked: list[Sequence[str]] = []
		self.integer_defaults: list[Optional[int]] = []
		self.integer_prompts: list[
			tuple[str, Optional[int], Optional[int], Optional[Sequence[int]]]
		] = []

	def _take(self, kind: str) -> object:
		if not self.script:
			raise AssertionError(
				f"The script has no answer for the {kind} prompt; prompts so far: {self.prompts!r}"
			)
		item = self.script.pop(0)
		if isinstance(item, Exception):
			raise item
		return item

	def _resolve(self, item: object, message: str, choices: Sequence[Choice]) -> object:
		if callable(item):
			return item(message, choices)
		return item

	def notify(self, text: str = "") -> None:
		self.notices.append(text)

	def select(
		self,
		message: str,
		choices: Sequence[Choice],
		*,
		default: Optional[str] = None,
		instruction: Optional[str] = None,
	) -> str:
		self.prompts.append(message)
		self.select_defaults.append(default)
		self.select_choice_values.append(tuple(choice.value for choice in choices))
		allowed = {choice.value for choice in choices}
		if default is not None and default not in allowed:
			raise AssertionError(
				f"{message!r} has default {default!r}, which is not one of {sorted(allowed)!r}"
			)
		item = self._resolve(self._take("select"), message, choices)
		if not isinstance(item, str) or item not in allowed:
			raise AssertionError(
				f"{message!r} received {item!r}; expected one of {sorted(allowed)!r}"
			)
		return item

	def checkbox(
		self,
		message: str,
		choices: Sequence[Choice],
		*,
		checked: Sequence[str] = (),
		instruction: Optional[str] = None,
	) -> list[str]:
		self.prompts.append(message)
		self.checkbox_checked.append(tuple(checked))
		item = self._resolve(self._take("checkbox"), message, choices)
		if isinstance(item, str):
			item = [item]
		if not isinstance(item, (list, tuple)):
			raise AssertionError(f"{message!r} received a non-list checkbox answer {item!r}")
		allowed = {choice.value for choice in choices}
		for value in item:
			if value not in allowed:
				raise AssertionError(
					f"{message!r} received {value!r}; expected values from {sorted(allowed)!r}"
				)
		return [str(value) for value in item]

	def text(
		self,
		message: str,
		*,
		default: str = "",
		instruction: Optional[str] = None,
	) -> str:
		self.prompts.append(message)
		self.text_defaults.append(default)
		item = self._take("text")
		if callable(item):
			item = item(message, ())
		if not isinstance(item, str):
			raise AssertionError(f"{message!r} received a non-text answer {item!r}")
		return item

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
		self.prompts.append(message)
		self.integer_defaults.append(default)
		self.integer_prompts.append((message, minimum, maximum, allowed))
		item = self._take("integer")
		if callable(item):
			item = item(message, ())
		if item is not None and (isinstance(item, bool) or not isinstance(item, int)):
			raise AssertionError(f"{message!r} received a non-integer answer {item!r}")
		return item

	def confirm(self, message: str, *, default: bool = True) -> bool:
		self.prompts.append(message)
		item = self._take("confirm")
		if not isinstance(item, bool):
			raise AssertionError(f"{message!r} received a non-boolean answer {item!r}")
		return item


def choose(value: str) -> Callable[[str, Sequence[Choice]], str]:
	"""Return a select answer that picks a value by name."""

	def selector(message: str, choices: Sequence[Choice]) -> str:
		values = {choice.value for choice in choices}
		if value not in values:
			raise AssertionError(f"{message!r} does not offer {value!r}; offers {sorted(values)!r}")
		return value

	return selector


def choose_label(label_fragment: str) -> Callable[[str, Sequence[Choice]], str]:
	"""Return a select or checkbox answer that picks by visible label fragment."""

	def selector(message: str, choices: Sequence[Choice]) -> Any:
		matches = [choice.value for choice in choices if label_fragment in choice.label]
		if len(matches) != 1:
			raise AssertionError(
				f"{message!r} has {len(matches)} choices containing {label_fragment!r}"
			)
		return matches[0]

	return selector


def check_all(*values: str) -> Callable[[str, Sequence[Choice]], list[str]]:
	"""Return a checkbox answer selecting the named values."""

	def selector(message: str, choices: Sequence[Choice]) -> list[str]:
		available = {choice.value for choice in choices}
		for value in values:
			if value not in available:
				raise AssertionError(f"{message!r} does not offer {value!r}")
		return list(values)

	return selector
