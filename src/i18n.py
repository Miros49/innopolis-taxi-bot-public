from __future__ import annotations

from typing import Any

from config import Languages
from texts import buttons as _buttons
from texts import messages as _messages


def _lookup(source: Any, key: str, language: int) -> str:
    value = getattr(source, key, None)
    if not isinstance(value, dict):
        raise KeyError(f"Unknown i18n key: {key}")

    text = value.get(language)
    if text is None:
        text = value.get(Languages.RUS)
    if text is None:
        raise KeyError(f"Missing language {language} for key {key}")
    return text


def msg(key: str, language: int, **kwargs) -> str:
    text = _lookup(_messages, key, language)
    return text.format(**kwargs) if kwargs else text


def btn(key: str, language: int) -> str:
    return _lookup(_buttons, key, language)
