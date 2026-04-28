"""
Завдання 4: Проксі (Proxy)
SmartTextReader + SmartTextChecker (логування) + SmartTextReaderLocker (обмеження доступу)
"""
from abc import ABC, abstractmethod
from typing import List
import re
import os


# ══════════════════════════════════════════════════════════════════════════════
#  Інтерфейс читача
# ══════════════════════════════════════════════════════════════════════════════

class ITextReader(ABC):
    """Спільний інтерфейс для реального класу та проксі"""

    @abstractmethod
    def read(self, filepath: str) -> List[List[str]]: ...


# ══════════════════════════════════════════════════════════════════════════════
#  Реальний суб'єкт
# ══════════════════════════════════════════════════════════════════════════════

class SmartTextReader(ITextReader):
    """
    Читає текстовий файл і повертає 2D масив:
    зовнішній масив — рядки, внутрішній — символи рядка.
    """

    def read(self, filepath: str) -> List[List[str]]:
        with open(filepath, encoding="utf-8") as f:
            lines = f.read().splitlines()
        return [list(line) for line in lines]


# ══════════════════════════════════════════════════════════════════════════════
#  Проксі 1 — SmartTextChecker (логування)
# ══════════════════════════════════════════════════════════════════════════════

class SmartTextChecker(ITextReader):
    """
    Проксі з логуванням:
    - виводить інформацію про відкриття, читання, закриття файлу
    - показує кількість рядків і символів
    """

    def __init__(self, reader: ITextReader):
        self._reader = reader

    def read(self, filepath: str) -> List[List[str]]:
        print(f"  [SmartTextChecker] ✓ Файл відкрито:    '{filepath}'")

        result = self._reader.read(filepath)

        total_chars = sum(len(row) for row in result)
        print(f"  [SmartTextChecker] ✓ Файл прочитано:   '{filepath}'")
        print(f"  [SmartTextChecker]   Рядків:   {len(result)}")
        print(f"  [SmartTextChecker]   Символів: {total_chars}")
        print(f"  [SmartTextChecker] ✓ Файл закрито:     '{filepath}'")

        return result


# ══════════════════════════════════════════════════════════════════════════════
#  Проксі 2 — SmartTextReaderLocker (обмеження доступу)
# ══════════════════════════════════════════════════════════════════════════════

class SmartTextReaderLocker(ITextReader):
    """
    Проксі з обмеженням доступу:
    - приймає регулярний вираз у конструкторі
    - якщо шлях до файлу відповідає регулярному виразу — виводить 'Access denied!'
    """

    def __init__(self, reader: ITextReader, locked_pattern: str):
        self._reader = reader
        self._pattern = re.compile(locked_pattern)

    def read(self, filepath: str) -> List[List[str]]:
        if self._pattern.search(filepath):
            print(f"  [SmartTextReaderLocker] 🔒 Access denied! Файл заблоковано: '{filepath}'")
            return []
        return self._reader.read(filepath)


# ══════════════════════════════════════════════════════════════════════════════
#  Допоміжна функція виводу результату
# ══════════════════════════════════════════════════════════════════════════════

def print_result(data: List[List[str]], max_lines: int = 4) -> None:
    if not data:
        return
    print(f"  Перші {min(max_lines, len(data))} рядків результату:")
    for row in data[:max_lines]:
        print(f"    {''.join(row)}")
    if len(data) > max_lines:
        print(f"    ... (ще {len(data) - max_lines} рядків)")


# ══════════════════════════════════════════════════════════════════════════════
#  Демонстрація
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    base = "task4_file"
    print("=" * 60)
    print("   ЗАВДАННЯ 4: Проксі — SmartTextReader")
    print("=" * 60)

    # ── 1. Реальний читач ─────────────────────────────────────────────────
    print("\n>>> 1. SmartTextReader (реальний об'єкт):")
    reader = SmartTextReader()
    data = reader.read(f"{base}/test.txt")
    print_result(data)

    # ── 2. Проксі з логуванням ────────────────────────────────────────────
    print("\n>>> 2. SmartTextChecker (проксі з логуванням):")
    checker = SmartTextChecker(SmartTextReader())
    data = checker.read(f"{base}/test.txt")
    print_result(data)

    print()
    checker.read(f"{base}/romeo_juliet.txt")

    # ── 3. Проксі з обмеженням доступу ───────────────────────────────────
    print("\n>>> 3. SmartTextReaderLocker (проксі з обмеженням):")
    # Блокуємо файли, що містять "secret" або "private"
    locker = SmartTextReaderLocker(SmartTextReader(), r"secret|private")

    print("\n  Спроба читати незаблокований файл (test.txt):")
    data = locker.read(f"{base}/test.txt")
    print_result(data)

    print("\n  Спроба читати заблокований файл (secret.txt):")
    locker.read(f"{base}/secret.txt")

    # ── 4. Ланцюжок проксі: Locker → Checker → Reader ────────────────────
    print("\n>>> 4. Ланцюжок проксі (Locker → Checker → Reader):")
    chained = SmartTextReaderLocker(
        SmartTextChecker(SmartTextReader()),
        r"secret"
    )

    print("\n  Незаблокований файл (romeo_juliet.txt) через ланцюжок:")
    data = chained.read(f"{base}/romeo_juliet.txt")
    print_result(data, max_lines=3)

    print("\n  Заблокований файл (secret.txt) через ланцюжок:")
    chained.read(f"{base}/secret.txt")
