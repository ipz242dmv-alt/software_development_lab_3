"""
Завдання 1: Адаптер (Adapter)
Logger → FileWriter через адаптер FileLogger
"""
from abc import ABC, abstractmethod
import os
from datetime import datetime


# ══════════════════════════════════════════════════════════════════════════════
#  ANSI кольори для консолі
# ══════════════════════════════════════════════════════════════════════════════

class Color:
    GREEN  = "\033[92m"
    RED    = "\033[91m"
    ORANGE = "\033[93m"
    RESET  = "\033[0m"


# ══════════════════════════════════════════════════════════════════════════════
#  Цільовий інтерфейс — Logger
# ══════════════════════════════════════════════════════════════════════════════

class ILogger(ABC):
    """Інтерфейс логера, з яким працює клієнт"""

    @abstractmethod
    def log(self, message: str) -> None: ...

    @abstractmethod
    def error(self, message: str) -> None: ...

    @abstractmethod
    def warn(self, message: str) -> None: ...


class Logger(ILogger):
    """Конкретний логер — виводить кольорові повідомлення у консоль"""

    def log(self, message: str) -> None:
        print(f"{Color.GREEN}[LOG]   {message}{Color.RESET}")

    def error(self, message: str) -> None:
        print(f"{Color.RED}[ERROR] {message}{Color.RESET}")

    def warn(self, message: str) -> None:
        print(f"{Color.ORANGE}[WARN]  {message}{Color.RESET}")


# ══════════════════════════════════════════════════════════════════════════════
#  Адаптований клас — FileWriter (несумісний інтерфейс)
# ══════════════════════════════════════════════════════════════════════════════

class FileWriter:
    """
    Клас запису у файл — має власний інтерфейс Write/WriteLine,
    несумісний з ILogger.
    """

    def __init__(self, filepath: str):
        self._filepath = filepath
        self._file = open(filepath, "a", encoding="utf-8")

    def write(self, text: str) -> None:
        """Записує текст без переносу рядка"""
        self._file.write(text)
        self._file.flush()

    def write_line(self, text: str) -> None:
        """Записує текст з переносом рядка"""
        self._file.write(text + "\n")
        self._file.flush()

    def close(self) -> None:
        self._file.close()

    def __del__(self):
        try:
            self._file.close()
        except Exception:
            pass


# ══════════════════════════════════════════════════════════════════════════════
#  Адаптер — FileLogger
# ══════════════════════════════════════════════════════════════════════════════

class FileLogger(ILogger):
    """
    Адаптер: реалізує інтерфейс ILogger,
    але делегує запис до FileWriter.
    """

    def __init__(self, filepath: str):
        self._writer = FileWriter(filepath)
        self._filepath = filepath

    def _timestamp(self) -> str:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def log(self, message: str) -> None:
        self._writer.write_line(f"[{self._timestamp()}] [LOG]   {message}")

    def error(self, message: str) -> None:
        self._writer.write_line(f"[{self._timestamp()}] [ERROR] {message}")

    def warn(self, message: str) -> None:
        self._writer.write_line(f"[{self._timestamp()}] [WARN]  {message}")

    def close(self) -> None:
        self._writer.close()

    def read_log(self) -> str:
        """Допоміжний метод — читає вміст лог-файлу для демонстрації"""
        with open(self._filepath, encoding="utf-8") as f:
            return f.read()


# ══════════════════════════════════════════════════════════════════════════════
#  Клієнтська функція — працює з будь-яким ILogger
# ══════════════════════════════════════════════════════════════════════════════

def run_application(logger: ILogger) -> None:
    """Клієнтський код — не знає, куди йдуть логи (консоль чи файл)"""
    logger.log("Застосунок запущено")
    logger.log("З'єднання з базою даних встановлено")
    logger.warn("Вільного місця на диску залишилось менше 10%")
    logger.error("Не вдалося завантажити конфігурацію: файл відсутній")
    logger.log("Запит оброблено за 142 мс")
    logger.warn("Повільний SQL-запит: 3200 мс")
    logger.error("Сесія користувача #42 протухла")
    logger.log("Застосунок завершив роботу")


# ══════════════════════════════════════════════════════════════════════════════
#  Демонстрація
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 60)
    print("   ЗАВДАННЯ 1: Адаптер — FileLogger")
    print("=" * 60)

    print("\n>>> Консольний логер (Logger):")
    console_logger = Logger()
    run_application(console_logger)

    print("\n>>> Файловий логер (FileLogger — адаптер для FileWriter):")
    log_path = "app.log"
    # Очищаємо старий файл якщо є
    if os.path.exists(log_path):
        os.remove(log_path)

    file_logger = FileLogger(log_path)
    run_application(file_logger)
    file_logger.close()

    print(f"  Записано у файл: {log_path}")
    print("\n  Вміст лог-файлу:")
    with open(log_path, encoding="utf-8") as f:
        for line in f:
            print(f"  {line}", end="")
