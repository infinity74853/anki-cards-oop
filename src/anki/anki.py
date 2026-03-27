"""Модуль с классом Anki для управления словами."""

import copy
import random
import time
from collections.abc import Iterator
from typing import Any, Optional


class TrainingSession:
    """
    Базовый класс для тренировочных сессий.

    Этот класс предоставляет основную функциональность для проведения
    тренировок: получение случайных слов, проверку переводов,
    учет времени и подсчет правильных ответов.
    """

    def __init__(self, anki: "Anki") -> None:
        """
        Инициализирует тренировочную сессию.

        Args:
            anki: Экземпляр класса Anki для работы со словами.
        """
        self.active: bool = True
        self._anki: "Anki" = anki
        self._start_time: float = time.time()
        self._end_time: float = self._start_time
        self._user_score: int = 0
        self._last_word: str | None = None

    def get_random_word(self) -> str:
        """
        Получает случайное слово из словаря.

        Returns:
            Случайное слово.

        Raises:
            ValueError: Если тренировочная сессия не активна.
        """
        if not self.active:
            raise ValueError("Тренировочная сессия не активна")

        word = self._anki.get_random_word()
        self._last_word = word
        return word

    def check_translation(self, word: str, translation: str) -> bool:
        """
        Проверяет правильность перевода слова.

        Args:
            word: Слово для проверки.
            translation: Перевод пользователя.

        Returns:
            True если перевод правильный, иначе False.

        Raises:
            ValueError: Если тренировочная сессия не активна или
                проверяется не последнее выданное слово.
        """
        if not self.active:
            raise ValueError("Тренировочная сессия не активна")

        # Защита от повторной проверки того же слова
        if word != self._last_word:
            raise ValueError(
                "Работаем только с последним выданным словом"
            )

        is_correct = self._anki.check_translation(word, translation)

        # Сбрасываем последнее слово после проверки
        self._last_word = None

        return is_correct

    def end_session(self) -> None:
        """
        Завершает тренировочную сессию.

        Raises:
            ValueError: Если тренировочная сессия не активна.
        """
        if not self.active:
            raise ValueError("Тренировочная сессия не активна")

        self.active = False
        self._end_time = time.time()
        self._anki.end_session()

    def get_stat(self) -> dict[str, Any]:
        """
        Возвращает статистику тренировочной сессии.

        Returns:
            Словарь со статистикой: количество правильных ответов
            и общее время.
        """
        if self.active:
            total_time = time.time() - self._start_time
        else:
            total_time = self._end_time - self._start_time

        return {
            "correct_answers": self._user_score,
            "total_time": total_time
        }


class ZeroMistakesTraining(TrainingSession):
    """
    Тренировка до первой ошибки.

    Тренировка завершается при первой же ошибке пользователя.
    """

    def check_translation(self, word: str, translation: str) -> bool:
        """
        Проверяет перевод и завершает тренировку при ошибке.

        Args:
            word: Слово для проверки.
            translation: Перевод пользователя.

        Returns:
            True если перевод правильный, иначе False.
        """
        is_correct = super().check_translation(word, translation)

        if is_correct:
            self._user_score += 1
        else:
            self.end_session()

        return is_correct


class TimeLimitedTraining(TrainingSession):
    """
    Тренировка с ограничением по времени.

    Тренировка завершается, когда истекает выделенное время.
    Пользователь может дать последний ответ без ограничений.
    """

    def __init__(self, anki: "Anki", time_limit: float = 60.0) -> None:
        """
        Инициализирует тренировку с ограничением по времени.

        Args:
            anki: Экземпляр класса Anki для работы со словами.
            time_limit: Лимит времени в секундах (по умолчанию 60 секунд).
        """
        super().__init__(anki)
        self._time_limit: float = time_limit

    def _is_time_expired(self) -> bool:
        """
        Проверяет, истекло ли время тренировки.

        Returns:
            True если время истекло, иначе False.
        """
        elapsed_time = time.time() - self._start_time
        return elapsed_time >= self._time_limit

    def check_translation(self, word: str, translation: str) -> bool:
        """
        Проверяет перевод с учетом временного лимита.

        Args:
            word: Слово для проверки.
            translation: Перевод пользователя.

        Returns:
            True если перевод правильный, иначе False.
        """
        # Проверяем время перед началом проверки
        time_expired = self._is_time_expired()

        is_correct = super().check_translation(word, translation)

        if is_correct:
            self._user_score += 1

        # Завершаем тренировку, если время истекло
        if time_expired:
            self.end_session()

        return is_correct


class Anki:
    """
    Класс для управления словами и их переводами.

    Этот класс обеспечивает хранение слов с их переводами,
    нормализацию строк и добавление новых слов с валидацией.

    Attributes:
        app_version (str): Версия приложения (атрибут класса).
    """

    app_version: str = '0.0.1'

    def __init__(self, *, words: Optional[dict[str, str]] = None) -> None:
        """
        Инициализирует экземпляр класса Anki.

        Args:
            words: Словарь со словами и переводами.
                Ключи и значения должны быть строками.
                По умолчанию None, тогда создается пустой словарь.

        Raises:
            ValueError: Если передан не словарь или если ключи/значения
                не являются строками.
        """
        self._words: dict[str, str] = {}
        self._session_active: bool = False

        if words is not None:
            self.words = words

    @staticmethod
    def normalize_word(word: Any) -> str:
        """
        Нормализует слово, приводя его к единому формату.

        Args:
            word: Слово для нормализации.

        Returns:
            Нормализованное слово.

        Raises:
            ValueError: Если переданное значение не является строкой.
        """
        if not isinstance(word, str):
            raise ValueError('Слово должно быть строкой')
        return word.strip().lower()

    def _normalize_dict(self, words_dict: dict[str, str]) -> dict[str, str]:
        """
        Нормализует все ключи и значения в словаре.

        Args:
            words_dict: Словарь для нормализации.

        Returns:
            Нормализованный словарь.

        Raises:
            ValueError: Если передан не словарь или если ключи/значения
                не являются строками.
        """
        if not isinstance(words_dict, dict):
            raise ValueError('Параметр words должен быть словарём')

        normalized: dict[str, str] = {}
        for key, value in words_dict.items():
            if not isinstance(key, str):
                raise ValueError(f'Ключ "{key}" должен быть строкой')
            if not isinstance(value, str):
                raise ValueError(
                    f'Значение для ключа "{key}" должно быть строкой'
                )

            normalized_key: str = self.normalize_word(key)
            normalized_value: str = self.normalize_word(value)
            normalized[normalized_key] = normalized_value

        return normalized

    @property
    def words(self) -> dict[str, str]:
        """
        Возвращает копию словаря со всеми словами и переводами.

        Returns:
            Словарь вида {слово: перевод}.
        """
        return copy.deepcopy(self._words)

    @words.setter
    def words(self, new_words: dict[str, str]) -> None:
        """
        Устанавливает новый словарь слов с нормализацией.

        Args:
            new_words: Новый словарь слов.

        Raises:
            ValueError: Если передан не словарь или если активна сессия.
        """
        if self._session_active:
            raise ValueError(
                "Нельзя полностью менять слова во время активной тренировки"
            )

        self._words = self._normalize_dict(new_words)

    def add_word(self, word: Any, translation: Any) -> None:
        """
        Добавляет новое слово с переводом в словарь.

        Args:
            word: Слово для добавления.
            translation: Перевод слова.

        Raises:
            ValueError: Если слово или перевод не являются строками.
        """
        if not isinstance(word, str):
            raise ValueError('Слово должно быть строкой')
        if not isinstance(translation, str):
            raise ValueError('Слово должно быть строкой')

        normalized_word: str = self.normalize_word(word)
        normalized_translation: str = self.normalize_word(translation)
        self._words[normalized_word] = normalized_translation

    def __contains__(self, word: Any) -> bool:
        """
        Проверяет наличие слова в колоде.

        Args:
            word: Слово для проверки.

        Returns:
            True, если слово есть в словаре, иначе False.

        Raises:
            ValueError: Если переданное значение не является строкой.
        """
        if not isinstance(word, str):
            raise ValueError('Слово должно быть строкой')

        normalized_word: str = self.normalize_word(word)
        return normalized_word in self._words

    def __str__(self) -> str:
        """
        Возвращает строковое представление объекта.

        Returns:
            Строковое представление объекта.
        """
        return f'Anki(words={len(self._words)})'

    def __len__(self) -> int:
        """
        Возвращает количество слов в колоде.

        Returns:
            Количество слов.
        """
        return len(self._words)

    def __iter__(self) -> Iterator[tuple[str, str]]:
        """
        Возвращает итератор по словам и их переводам.

        Returns:
            Итератор по элементам словаря.
        """
        return iter(self._words.items())

    def get_random_word(self) -> str:
        """
        Возвращает случайное слово из словаря.

        Returns:
            Случайное слово из колоды.

        Raises:
            ValueError: Если в словаре нет слов.
        """
        if not self._words:
            raise ValueError('В колоде нет слов')

        return random.choice(list(self._words.keys()))

    def get_translation(self, word: Any) -> str:
        """
        Возвращает перевод слова.

        Args:
            word: Слово для поиска перевода.

        Returns:
            Перевод слова.

        Raises:
            ValueError: Если слово не найдено или передан неверный тип.
        """
        if not isinstance(word, str):
            raise ValueError('Слово должно быть строкой')

        normalized_word: str = self.normalize_word(word)

        if normalized_word not in self._words:
            raise ValueError(f'Слово "{word}" не найдено в колоде')

        return self._words[normalized_word]

    def check_translation(self, word: Any, translation: Any) -> bool:
        """
        Проверяет правильность перевода слова.

        Args:
            word: Слово для проверки.
            translation: Перевод пользователя.

        Returns:
            True если перевод правильный, иначе False.

        Raises:
            ValueError: Если слово не найдено или передан неверный тип.
        """
        if not isinstance(word, str):
            raise ValueError('Слово должно быть строкой')
        if not isinstance(translation, str):
            raise ValueError('Перевод должен быть строкой')

        normalized_word: str = self.normalize_word(word)

        if normalized_word not in self._words:
            raise ValueError(f'Слово "{word}" не найдено в колоде')

        normalized_translation: str = self.normalize_word(translation)
        correct_translation: str = self.normalize_word(
            self._words[normalized_word]
        )

        return normalized_translation == correct_translation

    def start_zero_mistakes_training(self) -> TrainingSession:
        """
        Начинает тренировку до первой ошибки.

        Returns:
            Объект тренировочной сессии ZeroMistakesTraining.

        Raises:
            RuntimeError: Если тренировка уже активна.
        """
        if self._session_active:
            raise RuntimeError("Нельзя начать тренировку, если она уже начата")

        self._session_active = True
        return ZeroMistakesTraining(self)

    def start_time_limited_training(
        self, time_limit: float = 60.0
    ) -> TrainingSession:
        """
        Начинает тренировку с ограничением по времени.

        Args:
            time_limit: Лимит времени в секундах (по умолчанию 60 секунд).

        Returns:
            Объект тренировочной сессии TimeLimitedTraining.

        Raises:
            RuntimeError: Если тренировка уже активна.
        """
        if self._session_active:
            raise RuntimeError("Нельзя начать тренировку, если она уже начата")

        self._session_active = True
        return TimeLimitedTraining(self, time_limit)

    def end_session(self) -> None:
        """
        Завершает текущую тренировочную сессию.

        Raises:
            RuntimeError: Если тренировка не активна.
        """
        if not self._session_active:
            raise RuntimeError("Нельзя завершить неактивную сессию")

        self._session_active = False
