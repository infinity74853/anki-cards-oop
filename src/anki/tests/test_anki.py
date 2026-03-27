"""Тесты для класса Anki."""

import pytest
from anki.anki import Anki


def test_everything_works_ok():
    """Проверяет, что наш способ организации тестов работает."""
    assert True, "Что-то пошло не так"


def test_normalize_word_method_returns_valid_input_unchanged():
    """Метод `normalize_word` класса `Anki` должен вернуть переданную строку
    неизменённой, если:
     - строка записана в нижнем регистре,
     - в начале и в конце строки нет пробелов.
    """
    assert Anki.normalize_word("hello") == "hello", (
        "Метод `normalize_word` должен возвращать неизменённую строку,"
        " если данные корректны"
    )
    assert Anki.normalize_word("hello world") == "hello world", (
        "Метод `normalize_word` должен возвращать неизменённую строку,"
        " если в начале и в конце строки нет пробелов"
    )


@pytest.mark.parametrize(
    "word, case, expected", [
        (
            "hello",
            "корректных данных",
            "hello"
        ),
        (
            "hello world",
            "отсутствия пробельных символов в начале или конце строки",
            "hello world"
        ),
        (
            "python",
            "корректных данных",
            "python"
        )
    ]
)
def test_normalize_word_method_returns_valid_input_unchanged_parametrized(
    word, case, expected
):
    """Метод `normalize_word` класса `Anki` должен вернуть переданную строку
    неизменённой, если:
     - строка записана в нижнем регистре,
     - в начале и в конце строки нет пробелов.
    """
    assert Anki.normalize_word(word) == expected, (
        "Метод `normalize_word` должен возвращать неизменённую строку,"
        f" если {case}"
    )


@pytest.mark.parametrize(
    "word, expected", [
        ("pYtHoN", "python"),
        ("Hello World", "hello world"),
        ("   Python   ", "python"),
        ("\tHello World\n", "hello world"),
        ("  PyThOn  ", "python"),
        ("HELLO", "hello"),
    ]
)
def test_normalize_word_method_normalizes_word(word, expected):
    """Метод `normalize_word` класса `Anki` '
    f'должен выполнить нормализацию строки:
        - все символы приведены к нижнему регистру;
        - удалены пробелы в начале и в конце строки.
    """
    assert Anki.normalize_word(word) == expected, (
        "Метод `normalize_word` должен нормализовать"
        " некорректно отформатированные строки."
    )


@pytest.mark.parametrize('invalid_input', [
    1,
    42,
    3.14,
    [],
    [1, 2, 3],
    set(),
    True,
    False,
])
def test_normalize_word_raises_ValueError_on_invalid_input(invalid_input):
    """Метод `normalize_word` класса `Anki` должен выдавать исключение
    `ValueError`, если в качестве значения параметра `word`
    передана не строка.
    """
    with pytest.raises(ValueError, match='должно быть строкой'):
        Anki.normalize_word(invalid_input)
        pytest.fail(
            "Метод `normalize_word` должен выдавать ValueError"
            " для нестроковых параметров"
        )


@pytest.mark.parametrize('invalid_input', [
    [],           # список
    [1, 2, 3],    # список
    set(),        # множество
    42,           # число
    3.14,         # число с плавающей точкой
    True,         # булево
    False,        # булево
    "hello",      # строка - тоже должна вызывать ошибку (не словарь)
])
def test_anki_init_raises_ValueError_on_invalid_input(invalid_input):
    """Проверьте, что передача в параметр words значений,
    которые не являются словарём, вызывает ValueError.
    """
    # None - это валидное значение (по умолчанию)
    if invalid_input is None:
        anki = Anki(words=invalid_input)
        assert anki.words == {}
    elif isinstance(invalid_input, dict):
        # Словари - валидные данные
        anki = Anki(words=invalid_input)
        assert anki.words == {}
    else:
        # Все остальные типы должны вызывать ValueError
        with pytest.raises(ValueError, match='должен быть словарём'):
            Anki(words=invalid_input)
            pytest.fail(
                "Инициализация Anki должна вызывать ValueError"
                f" для параметра words типа {type(invalid_input).__name__}"
            )


@pytest.mark.parametrize('invalid_word, invalid_translation', [
    (123, "привет"),      # слово - число
    (None, "привет"),     # слово - None
    (["hello"], "привет"),  # слово - список
    ("hello", 456),       # перевод - число
    ("hello", None),      # перевод - None
    ("hello", ["привет"]),  # перевод - список
    (123, 456),           # оба - числа
    (None, None),         # оба - None
])
def test_anki_add_word_raises_ValueError_on_invalid_input(
    invalid_word, invalid_translation
):
    """Проверьте, что передача в word или translation значений,
    которые не являются строками, вызывает ValueError.
    """
    anki = Anki()

    with pytest.raises(ValueError, match='должно быть строкой'):
        anki.add_word(invalid_word, invalid_translation)
        pytest.fail(
            "Метод add_word должен вызывать ValueError"
            " для нестроковых параметров"
        )
