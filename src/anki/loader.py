"""Модуль с классами для загрузки и сохранения слов в различных форматах."""

import json
import pathlib
from typing import Callable, Optional, Protocol, Self

import requests


class LoaderProtocol(Protocol):
    """Протокол для загрузчиков слов."""

    def load_words(self) -> dict[str, str]:
        """Загружает слова из источника."""
        ...

    def save_words(self, words: dict[str, str]) -> None:
        """Сохраняет слова в источник."""
        ...

    @classmethod
    def from_source(cls, source: str) -> Self:
        """Создает экземпляр загрузчика из источника."""
        ...


class LoaderRegistry:
    """
    Реестр для регистрации и получения загрузчиков слов.
    Использует стратегии для определения подходящего загрузчика.
    """

    def __init__(self) -> None:
        """Инициализирует пустой реестр."""
        self._registry: dict[type[LoaderProtocol], Callable[[str], bool]] = {}

    def register(
        self,
        predicate: Callable[[str], bool],
    ) -> Callable[[type[LoaderProtocol]], type[LoaderProtocol]]:
        """
        Регистрирует класс загрузчик с функцией-предикатом.

        Args:
            predicate: Функция, которая определяет, подходит ли загрузчик
                       для данного источника.

        Returns:
            Декоратор для регистрации класса.
        """
        def decorator(cls: type[LoaderProtocol]) -> type[LoaderProtocol]:
            self._registry[cls] = predicate
            return cls

        return decorator

    def get_loader(self, source: str) -> type[LoaderProtocol]:
        """
        Находит подходящий класс загрузчика для источника.

        Args:
            source: Строка источника (путь к файлу или URL).

        Returns:
            Класс загрузчика.

        Raises:
            ValueError: Если подходящий загрузчик не найден.
        """
        for loader_cls, predicate in self._registry.items():
            if predicate(source):
                return loader_cls

        raise ValueError(f"Неизвестный источник: {source}")


# Создаем экземпляр реестра
loader_registry: LoaderRegistry = LoaderRegistry()


class BaseFileLoader:
    """
    Базовый класс для загрузчиков слов из файлов.
    """

    DEFAULT_FILE_PATH: str = "./words.txt"
    ENCODING: str = "utf-8"

    def __init__(self, *, file_path: Optional[str] = None) -> None:
        """
        Инициализирует экземпляр загрузчика.

        Args:
            file_path: Путь к файлу. Если не указан,
            используется DEFAULT_FILE_PATH.

        Raises:
            ValueError: Если путь является директорией.
        """
        if file_path is None:
            file_path = self.DEFAULT_FILE_PATH

        self._file_path: pathlib.Path = pathlib.Path(file_path)

        if self._file_path.exists() and self._file_path.is_dir():
            raise ValueError(
                f"Путь {file_path} является директорией, а должен быть файлом"
            )

    def load_words(self) -> dict[str, str]:
        """
        Загружает слова из файла.

        Returns:
            Словарь загруженных слов.
        """
        if not self._file_path.exists():
            return {}

        with self._file_path.open("r", encoding=self.ENCODING) as f:
            return self._load_from_file(f)

    def save_words(self, words: dict[str, str]) -> None:
        """
        Сохраняет слова в файл.

        Args:
            words: Словарь слов для сохранения.

        Raises:
            ValueError: Если words не является словарем.
        """
        if not isinstance(words, dict):
            raise ValueError("должен быть словарём")

        with self._file_path.open("w", encoding=self.ENCODING) as f:
            self._save_to_file(words, f)

    def _load_from_file(self, file_object) -> dict[str, str]:
        """
        Загружает слова из файлового объекта.

        Этот метод должен быть переопределен в дочерних классах.

        Args:
            file_object: Файловый объект для чтения.

        Returns:
            Словарь загруженных слов.

        Raises:
            NotImplementedError: Если метод не переопределен.
        """
        raise NotImplementedError(
            "Метод _load_from_file должен быть реализован в дочернем классе"
        )

    def _save_to_file(self, words: dict[str, str], file_object) -> None:
        """
        Сохраняет слова в файловый объект.

        Этот метод должен быть переопределен в дочерних классах.

        Args:
            words: Словарь слов для сохранения.
            file_object: Файловый объект для записи.

        Raises:
            NotImplementedError: Если метод не переопределен.
        """
        raise NotImplementedError(
            "Метод _save_to_file должен быть реализован в дочернем классе"
        )


@loader_registry.register(lambda s: s.endswith('.txt'))
class TextFileLoader(BaseFileLoader):
    """
    Загрузчик слов из текстового файла.
    """

    DEFAULT_FILE_PATH: str = "./words.txt"
    ENCODING: str = "cp1251"

    @classmethod
    def from_source(cls, source: str) -> Self:
        """
        Создает экземпляр загрузчика из строки источника.

        Args:
            source: Путь к файлу.

        Returns:
            Экземпляр TextFileLoader.
        """
        return cls(file_path=source)

    def _load_from_file(self, file_object) -> dict[str, str]:
        """
        Загружает слова из текстового файла.

        Args:
            file_object: Файловый объект для чтения.

        Returns:
            Словарь загруженных слов.
        """
        words: dict[str, str] = {}
        for line in file_object:
            line_str: str = line.strip()
            if not line_str:
                continue
            word, translation = line_str.split(",")
            words[word.strip()] = translation.strip()
        return words

    def _save_to_file(self, words: dict[str, str], file_object) -> None:
        """
        Сохраняет слова в текстовый файл.

        Args:
            words: Словарь слов для сохранения.
            file_object: Файловый объект для записи.
        """
        for word, translation in words.items():
            file_object.write(f'{word},{translation}\n')


@loader_registry.register(lambda s: s.endswith('.tsv'))
class TSVFileLoader(BaseFileLoader):
    """
    Загрузчик слов из TSV-файла.
    """

    DEFAULT_FILE_PATH: str = "./words.tsv"
    ENCODING: str = "utf-8"

    @classmethod
    def from_source(cls, source: str) -> Self:
        """
        Создает экземпляр загрузчика из строки источника.

        Args:
            source: Путь к файлу.

        Returns:
            Экземпляр TSVFileLoader.
        """
        return cls(file_path=source)

    def _load_from_file(self, file_object) -> dict[str, str]:
        """
        Загружает слова из TSV-файла.

        Args:
            file_object: Файловый объект для чтения.

        Returns:
            Словарь загруженных слов.
        """
        words: dict[str, str] = {}
        for line in file_object:
            line_str: str = line.strip()
            if not line_str:
                continue
            word, translation = line_str.split("\t")
            words[word.strip()] = translation.strip()
        return words

    def _save_to_file(self, words: dict[str, str], file_object) -> None:
        """
        Сохраняет слова в TSV-файл.

        Args:
            words: Словарь слов для сохранения.
            file_object: Файловый объект для записи.
        """
        for word, translation in words.items():
            file_object.write(f'{word}\t{translation}\n')


@loader_registry.register(lambda s: s.endswith('.json'))
class JsonFileLoader(BaseFileLoader):
    """
    Загрузчик слов из JSON-файла.
    """

    DEFAULT_FILE_PATH: str = "./words.json"
    ENCODING: str = "utf-8"

    @classmethod
    def from_source(cls, source: str) -> Self:
        """
        Создает экземпляр загрузчика из строки источника.

        Args:
            source: Путь к файлу.

        Returns:
            Экземпляр JsonFileLoader.
        """
        return cls(file_path=source)

    def _load_from_file(self, file_object) -> dict[str, str]:
        """
        Загружает слова из JSON-файла.

        Args:
            file_object: Файловый объект для чтения.

        Returns:
            Словарь загруженных слов.
        """
        words: dict[str, str] = json.load(file_object)

        for k, v in words.items():
            if not isinstance(k, str) or not isinstance(v, str):
                raise ValueError("Некорректные данные в файле")

        return words

    def _save_to_file(self, words: dict[str, str], file_object) -> None:
        """
        Сохраняет слова в JSON-файл.

        Args:
            words: Словарь слов для сохранения.
            file_object: Файловый объект для записи.
        """
        json.dump(
            words,
            file_object,
            indent=2,
            ensure_ascii=False
        )


@loader_registry.register(lambda s: s.startswith(('http://', 'https://')))
class JsonNetworkLoader:
    """
    Загрузчик слов из JSON по HTTP.
    """

    def __init__(self, url: str) -> None:
        """
        Инициализирует загрузчик с URL.

        Args:
            url: URL для загрузки JSON-данных.
        """
        self.url: str = url

    @classmethod
    def from_source(cls, source: str) -> Self:
        """
        Создает экземпляр загрузчика из строки источника.

        Args:
            source: URL для загрузки данных.

        Returns:
            Экземпляр JsonNetworkLoader.
        """
        return cls(url=source)

    def load_words(self) -> dict[str, str]:
        """
        Загружает слова по URL.

        Returns:
            Словарь загруженных слов.

        Raises:
            requests.RequestException: Если запрос не удался.
        """
        # pylint: disable=missing-timeout
        response: requests.Response = requests.get(self.url)
        response.raise_for_status()

        words: dict[str, str] = response.json()

        for k, v in words.items():
            if not isinstance(k, str) or not isinstance(v, str):
                raise ValueError("Некорректные данные получены по сети")

        return words

    def save_words(self, words: dict[str, str]) -> None:
        """
        Заглушка для сохранения слов.

        Args:
            words: Словарь слов (не используется).
        """
