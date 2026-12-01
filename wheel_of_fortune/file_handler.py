import random
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

try:
    from .decorators import log_errors
except ImportError:
    from decorators import log_errors

WORDS_PATH = Path(__file__).parent / "data" / "words.txt"

record_dir = WORDS_PATH.parent
if getattr(sys, "frozen", False):
    record_dir = Path(sys.executable).parent / "data"
RECORD_PATH = record_dir / "record.txt"


@log_errors
def _read_word_at(path, offset):
    """Прочитать слово по его позиции в файле."""
    with path.open("rb") as file:
        file.seek(offset)
        word = file.readline().decode("utf-8-sig").strip().lower()
    if not word.isalpha():
        raise ValueError(f"Файл {path.name} изменился во время игры")
    return word


@log_errors
def load_word_offsets(path=WORDS_PATH):
    """Собрать позиции уникальных слов, читая файл по одной строке."""
    positions = []
    seen_positions = {}
    offset = 0
    with path.open("rb") as file:
        for number, line in enumerate(file, start=1):
            start = offset
            offset += len(line)
            word = line.decode("utf-8-sig").strip().lower()
            if not word:
                continue
            if not word.isalpha():
                raise ValueError(f"Строка {number} файла {path.name} должна содержать только буквы")
            candidates = seen_positions.setdefault(hash(word), [])
            if any(_read_word_at(path, previous) == word for previous in candidates):
                continue
            positions.append(start)
            candidates.append(start)
    if not positions:
        raise ValueError(f"В файле {path.name} нет слов")
    return positions


def random_word_generator(path=WORDS_PATH, *, offsets=None):
    """Выдавать слова по одному в случайном порядке."""
    if offsets is None:
        offsets = load_word_offsets(path)
    else:
        offsets = list(offsets)
    random.shuffle(offsets)
    for offset in offsets:
        yield _read_word_at(path, offset)


@log_errors
def load_record():
    """Прочитать рекорд. При первом запуске вернуть ноль."""
    try:
        text = RECORD_PATH.read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        return 0
    if not text.isdecimal():
        raise ValueError("В record.txt должно быть целое неотрицательное число")
    return int(text)


@log_errors
def save_record(record):
    """Сохранить новый рекорд."""
    RECORD_PATH.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=RECORD_PATH.parent) as folder:
        temporary = Path(folder) / "record.txt"
        temporary.write_text(f"{record}\n", encoding="utf-8")
        temporary.replace(RECORD_PATH)
