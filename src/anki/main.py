"""Главный модуль для запуска игры Anki."""

import argparse
from types import TracebackType
from typing import Literal, Optional

from anki.anki import Anki
from anki.loader import loader_registry, LoaderProtocol, JsonNetworkLoader
from anki.ui import TextUI


class GameContext:
    """
    Контекстный менеджер для управления жизненным циклом игры.
    """

    def __init__(self, loader: LoaderProtocol, anki_game: Anki) -> None:
        """
        Инициализирует контекстный менеджер.

        Args:
            loader: Загрузчик для чтения и сохранения слов.
            anki_game: Экземпляр игры Anki.
        """
        self._loader: LoaderProtocol = loader
        self._anki_game: Anki = anki_game

    def __enter__(self) -> Anki:
        """
        Загружает слова при входе в контекст.

        Returns:
            Экземпляр игры для использования в контексте.
        """
        words: dict[str, str] = self._loader.load_words()
        self._anki_game.words = words
        return self._anki_game

    def __exit__(
        self,
        exc_type: Optional[type[BaseException]],
        exc_val: Optional[BaseException],
        exc_tb: Optional[TracebackType],
    ) -> Literal[False]:
        """
        Сохраняет слова при выходе из контекста.

        Args:
            exc_type: Тип исключения, если оно произошло.
            exc_val: Значение исключения.
            exc_tb: Трассировка исключения.

        Returns:
            False, чтобы не подавлять исключения.
        """
        if not isinstance(self._loader, JsonNetworkLoader):
            try:
                self._loader.save_words(self._anki_game.words)
            except (OSError, ValueError, KeyError) as e:
                # Сохраняем специфичные исключения
                if exc_type is None:
                    raise
                # Если уже есть исключение, просто логируем
                print(f"Ошибка при сохранении: {e}")
        return False


def get_loader(source: str) -> LoaderProtocol:
    """
    Находит подходящий загрузчик для источника и создает его экземпляр.

    Args:
        source: Источник для получения слов (файл или URL).

    Returns:
        Экземпляр загрузчика.

    Raises:
        ValueError: Если подходящий загрузчик не найден.
    """
    loader_cls: type[LoaderProtocol] = loader_registry.get_loader(source)
    return loader_cls.from_source(source)


def main() -> None:
    """
    Основная функция запуска игры.
    """
    parser = argparse.ArgumentParser(
        prog="anki",
        description="Игра для изучения иностранных слов",
        epilog="Примеры использования: anki --source=words.txt"
    )

    parser.add_argument(
        "--source",
        default="./words.txt",
        help="Путь до файла со словами или URL для загрузки слов",
        metavar="SOURCE_PATH",
    )

    args = parser.parse_args()

    try:
        loader: LoaderProtocol = get_loader(args.source)
        anki: Anki = Anki()

        with GameContext(loader, anki):
            ui: TextUI = TextUI(anki)
            ui.main_loop()
    except KeyboardInterrupt:
        print("\n\nДо свидания!")
    except Exception as e:
        print(f"\nПроизошла ошибка: {e}")
        print("Игра завершена.")
        raise


if __name__ == "__main__":
    main()
