"""Описание ошибок для человека никогда не бывает пустым."""

from max2tg.util.errors import describe_error


class BackoffError(Exception):
    """Как в pyromax: бросается без текста."""


def test_own_text_is_shown_as_is() -> None:
    assert describe_error(RuntimeError("нет токена")) == "нет токена"


def test_error_without_text_is_named_by_class() -> None:
    assert describe_error(BackoffError()) == "BackoffError"
    assert describe_error(TimeoutError()) == "TimeoutError"


def test_wrapped_cause_is_appended() -> None:
    try:
        try:
            raise ConnectionResetError("reset by peer")
        except ConnectionResetError as inner:
            raise BackoffError from inner
    except BackoffError as error:
        assert describe_error(error) == "BackoffError ← ConnectionResetError: reset by peer"


def test_context_hidden_with_from_none_is_not_shown() -> None:
    try:
        try:
            raise KeyError("inner")
        except KeyError:
            raise ValueError("outer") from None
    except ValueError as error:
        assert describe_error(error) == "outer"


def test_broken_str_does_not_break_description() -> None:
    class Broken(Exception):
        def __str__(self) -> str:
            raise RuntimeError("boom")

    assert describe_error(Broken()) == "Broken"


def test_long_text_is_trimmed() -> None:
    described = describe_error(ValueError("x" * 5000))
    assert len(described) == 1000 and described.endswith("…")


def test_cause_cycle_does_not_hang() -> None:
    first = ValueError("a")
    second = ValueError("b")
    first.__cause__ = second
    second.__cause__ = first
    assert describe_error(first) == "a ← ValueError: b"
