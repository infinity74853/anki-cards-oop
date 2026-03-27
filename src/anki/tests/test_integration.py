"""Интеграционные тесты для игры Anki."""

import pytest
from anki.anki import Anki
from anki.loader import TextFileLoader


@pytest.fixture()
def temp_file(tmp_path):  # Оставляем имя фикстуры как было
    """Фикстура создает временный файл."""
    path = tmp_path / "integration_test_words.txt"
    # Создаем файл с начальными данными в cp1251
    path.write_text("hello,привет\nworld,мир\n", encoding="cp1251")
    return str(path)


def test_integration(temp_file):  # pylint: disable=redefined-outer-name
    """Интеграционный тест полного сценария работы приложения."""
    # 1. Создаем TextFileLoader с временным файлом
    loader = TextFileLoader(file_path=temp_file)

    # 2. Загружаем слова методом load_words()
    loaded_words = loader.load_words()
    assert loaded_words == {"hello": "привет", "world": "мир"}

    # 3. Создаем Anki с загруженными словами
    anki = Anki(words=loaded_words)

    # 4. Проверяем, что свойство words возвращает правильные слова
    words_from_anki = anki.words
    assert words_from_anki == {"hello": "привет", "world": "мир"}

    # 5. Добавляем новое слово через add_word()
    anki.add_word("python", "питон")

    # Проверяем, что слово добавилось
    updated_words = anki.words
    assert updated_words == {
        "hello": "привет",
        "world": "мир",
        "python": "питон"
    }

    # 6. Сохраняем слова через save_words()
    loader.save_words(updated_words)

    # 7. Проверяем, что файл содержит все слова
    saved_words = loader.load_words()
    assert saved_words == updated_words

    # Дополнительная проверка: читаем файл напрямую
    with open(temp_file, 'r', encoding='cp1251') as f:
        content = f.read()

    expected_lines = [
        "hello,привет\n",
        "world,мир\n",
        "python,питон\n"
    ]
    for line in expected_lines:
        assert line in content
