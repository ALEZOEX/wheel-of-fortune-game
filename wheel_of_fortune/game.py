try:
    from . import decorators, file_handler, utils
except ImportError:
    import decorators
    import file_handler
    import utils


def _prompt(message, parser):
    """Повторять запрос при неверном вводе."""
    while True:
        try:
            return parser(input(message))
        except ValueError as error:
            print(f"{error}. Попробуй ещё раз.")


def _play_round(word, lives):
    """Вернуть True, если игрок угадал слово."""
    guesses = set()
    while lives:
        print(utils.mask_word(word, guesses))
        print(f"Количество жизней: {utils.show_lives(lives)}")
        guess = _prompt("Назови букву или слово целиком: ", utils.parse_guess)
        if guess in guesses:
            print("Этот ответ уже был.")
            continue
        guesses.add(guess)
        if guess == word or all(letter in guesses for letter in word):
            print(f"Слово отгадано: {word}")
            decorators.logger.info("Слово %r угадано", word)
            return True
        if len(guess) == 1 and guess in word:
            continue
        lives -= 1
        print(
            f"Буквы «{guess}» нет в слове." if len(guess) == 1 else "Слово не угадано."
        )
    print(f"Жизни закончились. Загаданное слово: {word}")
    return False


@decorators.timer
def play_game():
    """Провести сессию и вернуть количество угаданных слов."""
    offsets = file_handler.load_word_offsets()
    try:
        best = file_handler.load_record()
    except (OSError, ValueError) as error:
        print(f"Не удалось прочитать рекорд: {error}")
        best = 0

    total = len(offsets)
    record = 0
    print("=== ПОЛЕ ЧУДЕС ===")
    print(f"Лучший рекорд: {best}")
    print("Выбери сложность:")
    for number, (name, lives) in utils.DIFFICULTIES.items():
        print(f"{number}. {name} ({lives} жизней)")

    try:
        difficulty, lives = _prompt("Твой выбор: ", utils.parse_difficulty)
        decorators.logger.info("Игра началась, уровень: %s", difficulty)
        words = file_handler.random_word_generator(offsets=offsets)
        for number, word in enumerate(words, start=1):
            print(f"\nСлово №{number} из {total}")
            if _play_round(word, lives):
                record += 1
            print(f"Угадано слов: {record}")
            if number == total:
                print("Поздравляю, список слов пройден!")
                if record == total:
                    print("Ты угадал все слова из списка.")
                break
            if not _prompt("Сыграть ещё раз? (да/нет): ", utils.parse_continue):
                break
    except (EOFError, KeyboardInterrupt):
        print("\nИгра прервана.")

    if record > best:
        try:
            file_handler.save_record(record)
        except (OSError, ValueError) as error:
            print(f"Не удалось записать рекорд: {error}")
        else:
            print(f"Новый рекорд: {record}. Предыдущий: {best}.")
            best = record

    print(f"\nУгадано слов: {record} из {total}")
    print(f"Лучший рекорд: {best}")
    decorators.logger.info("Игра завершена. Угадано слов: %s из %s", record, total)
    return record


def main():
    """Запуск игры."""
    try:
        decorators.configure_logging()
    except OSError as error:
        print(f"Не удалось открыть game.log: {error}")
    try:
        play_game()
    except FileNotFoundError:
        print(f"Файл со словами не найден: {file_handler.WORDS_PATH}")
        return 1
    except (OSError, ValueError) as error:
        print(f"Не удалось прочитать список слов: {error}")
        return 1
    return 0
