try:
    from .decorators import log_errors
except ImportError:
    from decorators import log_errors

DIFFICULTIES = {
    "1": ("Лёгкий", 7),
    "2": ("Средний", 5),
    "3": ("Сложный", 3),
}


def mask_word(word: str, guesses: set[str]) -> str:
    """Показать открытые буквы и скрыть остальные."""
    return "".join(letter if letter in guesses else "■" for letter in word)


def show_lives(lives: int) -> str:
    """Показать оставшиеся жизни сердечками."""
    return "♥" * lives


@log_errors
def parse_guess(text: str) -> str:
    """Принять букву или слово без пробелов и цифр."""
    guess = text.strip().lower()
    if not guess.isalpha():
        raise ValueError("Введи букву или слово, состоящее из букв")
    return guess


@log_errors
def parse_difficulty(text: str) -> tuple[str, int]:
    """Вернуть название уровня и число жизней."""
    choice = text.strip()
    if choice not in DIFFICULTIES:
        raise ValueError("Выбери 1, 2 или 3")
    return DIFFICULTIES[choice]


@log_errors
def parse_continue(text: str) -> bool:
    """Превратить ответ «да» или «нет» в логическое значение."""
    answer = text.strip().lower()
    if answer not in {"да", "нет"}:
        raise ValueError("Ответь «да» или «нет»")
    return answer == "да"
