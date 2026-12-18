"""Описание ошибок для человека."""

from __future__ import annotations

#: Сколько звеньев цепочки причин показывать: дальше обычно повторы.
MAX_CAUSES = 3

#: Предел длины описания: ответ бота длиннее 4096 символов Telegram отвергает,
#: и человек не получил бы вообще ничего.
MAX_LENGTH = 1000


def describe_error(error: BaseException) -> str:
    """Описать исключение так, чтобы описание никогда не было пустым.

    Часть исключений (pyromax ``BackoffError``, голый ``TimeoutError``) несёт
    пустой текст, и человек получал «Не удалось подключить аккаунт:» без
    единого слова о причине. Поэтому без текста называем класс, а к нему
    добавляем причины, которые библиотека обернула через ``raise ... from``.
    """
    # Свой текст ошибки показываем как есть: класс к нему ничего не добавит.
    parts = [_text(error) or type(error).__name__]
    seen = {id(error)}
    current = _cause(error)
    while current is not None and id(current) not in seen and len(parts) <= MAX_CAUSES:
        seen.add(id(current))
        text = _text(current)
        name = type(current).__name__
        parts.append(f"{name}: {text}" if text else name)
        current = _cause(current)
    described = " ← ".join(parts)
    if len(described) > MAX_LENGTH:
        described = described[: MAX_LENGTH - 1] + "…"
    return described


def _cause(error: BaseException) -> BaseException | None:
    """Причина ошибки по правилам самого Python: ``from None`` её скрывает."""
    if error.__cause__ is not None:
        return error.__cause__
    if error.__suppress_context__:
        return None
    return error.__context__


def _text(error: BaseException) -> str:
    """Текст ошибки в одну строку; сломанный ``__str__`` не роняет описание."""
    try:
        return " ".join(str(error).split())
    except Exception:
        return ""
