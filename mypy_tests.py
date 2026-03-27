"""Модуль для тестирования протоколов и типизации."""

from typing import Protocol


class StorageProtocol(Protocol):
    """
    Протокол для хранилища данных.

    Определяет интерфейс для сохранения и загрузки данных.
    """

    def save(self, data: str) -> bool:
        """
        Сохраняет данные.

        Args:
            data: Строка для сохранения.

        Returns:
            bool: True если сохранение успешно, иначе False.
        """
        ...

    def load(self) -> str:
        """
        Загружает данные.

        Returns:
            str: Загруженные данные.
        """
        ...


class FileStorage:
    """
    Реализация хранилища с использованием файла.
    """

    def save(self, data: str) -> bool:
        """
        Сохраняет данные в файл.

        Args:
            data: Строка для сохранения.

        Returns:
            bool: True если сохранение успешно.
        """
        # Здесь могла быть реальная реализация
        return True

    def load(self) -> str:
        """
        Загружает данные из файла.

        Returns:
            str: Загруженные данные.
        """
        return "data"


def process_storage(storage: StorageProtocol) -> None:
    """
    Обрабатывает хранилище, используя его методы.

    Args:
        storage: Объект, реализующий StorageProtocol.
    """
    storage.save("test")
    data: str = storage.load()
    # Используем data, чтобы избежать
    # предупреждения о неиспользуемой переменной
    print(f"Loaded data: {data}")


if __name__ == "__main__":
    file_storage = FileStorage()
    process_storage(file_storage)
