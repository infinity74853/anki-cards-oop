"""Модуль с классом TextUI для пользовательского интерфейса."""

import time
from typing import TYPE_CHECKING, Callable, List, Tuple

if TYPE_CHECKING:
    from anki.anki import Anki


class TextUI:
    """
    Класс для пользовательского интерфейса игры Anki.
    """

    STOP_WORD: str = 'СТОП'

    def __init__(self, anki_game: 'Anki') -> None:
        """
        Инициализирует экземпляр класса TextUI.

        Args:
            anki_game: Экземпляр класса Anki для работы со словами.
        """
        self._anki_game: 'Anki' = anki_game
        self._is_running: bool = False

        # Определение команд: (функция, описание, условие_видимости)
        self._command_definition: List[
            Tuple[Callable[..., None], str, Callable[[], bool]]
        ] = [
            (self.start_game, "Начать игру", lambda: len(self._anki_game) > 0),
            (self.add_words, "Добавить слова", lambda: True),
            (
                self.train_until_mistake,
                "Тренировка до первой ошибки",
                lambda: len(self._anki_game) > 0
            ),
            (
                self.train_until_time_runs_out,
                "Тренировка на время",
                lambda: len(self._anki_game) > 0
            ),
            (self.show_words, "Показать все слова",
             lambda: len(self._anki_game) > 0),
            (self.find_translation, "Найти перевод",
             lambda: len(self._anki_game) > 0),
            (self.stop, "Выход", lambda: True),
        ]

    def _has_words(self) -> bool:
        """
        Проверяет, есть ли слова в колоде.

        Returns:
            True если есть слова, иначе False.
        """
        try:
            return len(self._anki_game) > 0
        except TypeError:
            try:
                words = self._anki_game.words
                if isinstance(words, dict):
                    return len(words) > 0
                return bool(words)
            except (AttributeError, TypeError):
                return False

    def get_available_commands(self) -> List[Tuple[Callable[..., None], str]]:
        """
        Возвращает доступные команды для меню.

        Returns:
            Список кортежей (функция, описание) для доступных команд.
        """
        commands = []
        for func, description, is_visible in self._command_definition:
            if is_visible():
                commands.append((func, description))
        return commands

    def start_game(self) -> None:
        """
        Запускает основной режим игры.
        """
        if not self._has_words():
            print('В колоде нет слов. Сначала добавьте слова для игры.')
            return

        print(f'Чтобы закончить, введите {self.STOP_WORD}')

        score: int = 0
        total_time: float = 0.0

        while True:
            try:
                word: str = self._anki_game.get_random_word()
            except ValueError as e:
                print(e)
                return

            print(f'Ваше слово: {word}')
            user_answer: str = input('Ваш перевод: ').strip()

            if user_answer.upper() == self.STOP_WORD:
                break

            try:
                start_time: float = time.time()
                is_correct: bool = self._anki_game.check_translation(
                    word, user_answer
                )
                end_time: float = time.time()
                answer_time: float = end_time - start_time
                total_time += answer_time

                if is_correct:
                    print(f'Верно! Время на ответ: {answer_time:.2f} секунд')
                    score += 1
                else:
                    correct_translation: str = self._anki_game.get_translation(
                        word)
                    print(
                        f'Неправильно, правильный ответ: '
                        f'{correct_translation} '
                        f'(Время на ответ: {answer_time:.2f} секунд)'
                    )
            except ValueError as e:
                print(f'Ошибка: {e}')

        print('Спасибо за игру!')
        if score:
            average_time: float = total_time / score
            print(f'Ваш итоговый счет: {score}')
            print(
                f'Время игры: {total_time:.2f} секунд '
                f'(среднее время: {average_time:.2f} сек.)'
            )
        else:
            print(f'Ваш итоговый счет: {score}')
            print(f'Время игры: {total_time:.2f} секунд')

    def add_words(self) -> None:
        """
        Добавляет новые слова в колоду.
        """
        print(f'Чтобы закончить, введите {self.STOP_WORD}')

        while True:
            word: str = input('Введите слово: ').strip()
            if word.upper() == self.STOP_WORD:
                break

            translation: str = input('Введите перевод: ').strip()
            if translation.upper() == self.STOP_WORD:
                break

            try:
                self._anki_game.add_word(word, translation)
                print(f'Слово "{word}" добавлено!')
            except ValueError as e:
                print(f'Ошибка: {e}')

    def find_translation(self) -> None:
        """
        Находит перевод слова в словаре игры.
        """
        print('Поиск перевода слова')
        word: str = input('Введите слово для поиска: ').strip()

        if not word:
            print('Вы не ввели слово.')
            return

        try:
            # Проверяем наличие слова (используем оператор in)
            if word in self._anki_game:
                translation = self._anki_game.get_translation(word)
                print(f'Перевод слова "{word}": {translation}')
            else:
                print(f'Слово "{word}" не найдено в словаре.')
        except ValueError as e:
            print(f'Ошибка: {e}')

    def show_words(self) -> None:
        """
        Выводит все слова и их переводы в формате "слово - перевод".
        """
        try:
            word_count: int = len(self._anki_game)
        except TypeError:
            words = self._anki_game.words
            word_count = len(words) if isinstance(words, dict) else 0

        if word_count == 0:
            print('В колоде нет слов.')
            return

        print(f'Всего слов: {word_count}')

        try:
            for word, translation in self._anki_game:
                print(f'{word} - {translation}')
        except TypeError:
            words = self._anki_game.words
            if isinstance(words, dict):
                for word, translation in words.items():
                    print(f'{word} - {translation}')

    def train_until_mistake(self) -> None:
        """
        Режим игры до первой ошибки.
        """
        if not self._has_words():
            print('В колоде нет слов. Сначала добавьте слова для игры.')
            return

        print(f'Режим: игра до первой ошибки! '
              f'Чтобы выйти вручную, введите {self.STOP_WORD}')

        try:
            training_session = self._anki_game.start_zero_mistakes_training()
        except RuntimeError as e:
            print(f'Ошибка: {e}')
            return

        while training_session.active:
            try:
                word: str = training_session.get_random_word()
            except ValueError as e:
                print(e)
                training_session.end_session()
                break

            print(f'Ваше слово: {word}')
            user_answer: str = input('Ваш перевод: ').strip()

            if user_answer.upper() == self.STOP_WORD:
                training_session.end_session()
                break

            try:
                is_correct: bool = training_session.check_translation(
                    word, user_answer)

                if is_correct:
                    print('Верно!')
                else:
                    print('Ошибка! Игра завершена.')
                    break

            except ValueError as e:
                print(f'Ошибка: {e}')
                training_session.end_session()
                break

        stats = training_session.get_stat()
        print(f'Правильных ответов: {stats["correct_answers"]}')
        print(f'Время игры: {stats["total_time"]:.2f} секунд')

    def train_until_time_runs_out(self) -> None:
        """
        Режим игры с ограничением по времени.
        """
        if not self._has_words():
            print('В колоде нет слов. Сначала добавьте слова для игры.')
            return

        # Запрашиваем время у пользователя
        try:
            time_input = input(
                'Введите время игры в секундах (по умолчанию 60): ').strip()
            if time_input:
                time_limit = float(time_input)
            else:
                time_limit = 60.0
        except ValueError:
            print('Некорректный ввод времени. Использую 60 секунд.')
            time_limit = 60.0

        print(f'Режим: игра на время ({time_limit} секунд)! '
              f'Чтобы выйти вручную, введите {self.STOP_WORD}')
        print('Внимание: на последний ответ дается полное время!')

        try:
            training_session = self._anki_game.start_time_limited_training(
                time_limit)
        except RuntimeError as e:
            print(f'Ошибка: {e}')
            return

        while training_session.active:
            try:
                word: str = training_session.get_random_word()
            except ValueError as e:
                print(e)
                training_session.end_session()
                break

            print(f'Ваше слово: {word}')
            user_answer: str = input('Ваш перевод: ').strip()

            if user_answer.upper() == self.STOP_WORD:
                training_session.end_session()
                break

            try:
                is_correct: bool = training_session.check_translation(
                    word, user_answer)

                if is_correct:
                    print('Верно!')
                else:
                    print('Неправильно!')

                # Проверяем активность сессии (может завершиться по времени)
                if not training_session.active:
                    print('Время вышло! Игра завершена.')
                    break

            except ValueError as e:
                print(f'Ошибка: {e}')
                training_session.end_session()
                break

        stats = training_session.get_stat()
        print(f'Правильных ответов: {stats["correct_answers"]}')
        print(f'Общее время игры: {stats["total_time"]:.2f} секунд')

        # Вычисляем среднее время на ответ
        if stats["correct_answers"] > 0:
            avg_time = stats["total_time"] / stats["correct_answers"]
            print(f'Среднее время на правильный ответ: {avg_time:.2f} секунд')

    def stop(self) -> None:
        """
        Останавливает главный цикл.
        """
        self._is_running = False
        print('До свидания!')

    def main_loop(self) -> None:
        """
        Главный цикл с динамическим меню.
        """
        self._is_running = True

        while self._is_running:
            menu_choices: List[str] = []
            commands: dict[str, Callable[..., None]] = {}

            # Формируем меню из доступных команд
            available_commands = self.get_available_commands()
            for i, (func, description) in enumerate(available_commands, 1):
                menu_choices.append(f"{i}. {description}")
                commands[str(i)] = func

            # Показываем меню
            print("\nМеню:")
            print("\n".join(menu_choices))
            choice = input("Выберите пункт: ").strip()

            if choice in commands:
                commands[choice]()
            else:
                print("Неверный пункт меню")
