"""Тесты для класса TextFileLoader."""

import pytest
from anki.loader import TextFileLoader


@pytest.fixture()
def temp_file(tmp_path):  # Переименовали фикстуру
    """Фикстура создает временный файл с тестовыми данными."""
    path = tmp_path / "test_words.txt"
    # Используем cp1251 для совместимости с кодом
    path.write_text("hello,привет\n", encoding="cp1251")
    return str(path)


@pytest.fixture()
def empty_temp_file(tmp_path):  # Переименовали фикстуру
    """Фикстура создает пустой временный файл."""
    path = tmp_path / "empty_words.txt"
    return str(path)


def test_load_words_loads_words_from_comma_separated_values(temp_file):
    """Метод `load_words` класса `TextFileLoader` должен выполнить
    загрузку слов из файла, путь до которого передан
    при инициализации экземпляра класса `TextFileLoader`.
    """
    loader = TextFileLoader(file_path=temp_file)
    words = loader.load_words()
    assert words == {"hello": "привет"}


def test_load_words_returns_empty_dict_when_file_not_exists():
    """Метод `load_words` должен возвращать пустой словарь,
    если файл не существует.
    """
    loader = TextFileLoader(file_path="./non_existent_file.txt")
    words = loader.load_words()
    assert not words  # Упростили: вместо words == {}


def test_save_words_saves_words_as_comma_separated_values(empty_temp_file):
    """Проверьте, что слова сохраняются в файл в формате «слово,перевод»."""
    loader = TextFileLoader(file_path=empty_temp_file)

    words_to_save = {"python": "питон", "code": "код", "hello": "привет"}
    loader.save_words(words_to_save)

    # Читаем файл и проверяем содержимое (используем cp1251)
    with open(empty_temp_file, 'r', encoding='cp1251') as f:
        content = f.read()

    expected_lines = ["python,питон\n", "code,код\n", "hello,привет\n"]
    for line in expected_lines:
        assert line in content

    # Проверяем, что можно загрузить сохраненные слова
    loaded_words = loader.load_words()
    assert loaded_words == words_to_save


def test_save_words_raises_value_error_on_invalid_input(empty_temp_file):
    """Метод `save_words` должен вызывать ValueError,
    если передан не словарь.
    """
    loader = TextFileLoader(file_path=empty_temp_file)

    with pytest.raises(ValueError, match='должен быть словарём'):
        loader.save_words(["not", "a", "dict"])  # type: ignore[arg-type]

    with pytest.raises(ValueError, match='должен быть словарём'):
        loader.save_words("string instead of dict")  # type: ignore[arg-type]

    with pytest.raises(ValueError, match='должен быть словарём'):
        loader.save_words(None)  # type: ignore[arg-type]
