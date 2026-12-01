import logging
import time
from functools import wraps

logger = logging.getLogger("wheel_of_fortune")
logger.addHandler(logging.NullHandler())
logger.propagate = False


def configure_logging():
    """Открыть журнал игры в UTF-8."""
    if any(isinstance(handler, logging.FileHandler) for handler in logger.handlers):
        return
    handler = logging.FileHandler("game.log", encoding="utf-8")
    handler.setFormatter(logging.Formatter(
        "[%(asctime)s] %(levelname)s: %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
    ))
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)


def timer(function):
    """Вывести и записать в журнал время выполнения функции."""
    @wraps(function)
    def timed(*args, **kwargs):
        start = time.time()
        try:
            return function(*args, **kwargs)
        finally:
            minutes, seconds = divmod(int(time.time() - start), 60)
            print(f"Время игры: {minutes} мин {seconds} сек")
            logger.info("Время игры: %s мин %s сек", minutes, seconds)

    return timed


def log_errors(function):
    """Записать исключение в журнал и передать его вызывающему коду."""
    @wraps(function)
    def logged(*args, **kwargs):
        try:
            return function(*args, **kwargs)
        except Exception as error:
            logger.error("%s - %s", type(error).__name__, error)
            raise

    return logged
