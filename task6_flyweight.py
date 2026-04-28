"""
Завдання 6: Легковаговик (Flyweight)
Перетворення тексту книги в LightHTML з оптимізацією пам'яті
"""
import sys
import os
from typing import List, Dict, Tuple, Optional
from enum import Enum


# ══════════════════════════════════════════════════════════════════════════════
#  LightHTML (перенесено з task5 для автономності)
# ══════════════════════════════════════════════════════════════════════════════

class DisplayType(Enum):
    BLOCK  = "block"
    INLINE = "inline"

class ClosingType(Enum):
    SINGLE = "single"
    PAIRED = "paired"


class LightNode:
    pass

class LightTextNode(LightNode):
    __slots__ = ("_text",)

    def __init__(self, text: str):
        self._text = text

    def outer_html(self, indent: int = 0) -> str:
        return "  " * indent + self._text


# ══════════════════════════════════════════════════════════════════════════════
#  Звичайний LightElementNode (БЕЗ Легковаговика)
# ══════════════════════════════════════════════════════════════════════════════

class LightElementNode(LightNode):
    """Звичайний елемент — зберігає ВСІ дані в кожному екземплярі"""

    def __init__(self, tag: str, display: DisplayType,
                 closing: ClosingType, css_classes: List[str] = None):
        self.tag = tag
        self.display = display
        self.closing = closing
        self.css_classes: List[str] = css_classes or []
        self.children: List[LightNode] = []

    def add(self, node: LightNode) -> "LightElementNode":
        self.children.append(node)
        return self

    def outer_html(self, indent: int = 0) -> str:
        pad = "  " * indent
        classes = f' class="{" ".join(self.css_classes)}"' if self.css_classes else ""
        open_tag = f"<{self.tag}{classes}>"
        close_tag = f"</{self.tag}>"
        if not self.children:
            return f"{pad}{open_tag}{close_tag}"
        if len(self.children) == 1 and isinstance(self.children[0], LightTextNode):
            return f"{pad}{open_tag}{self.children[0]._text}{close_tag}"
        inner = "\n".join(c.outer_html(indent+1) for c in self.children)
        return f"{pad}{open_tag}\n{inner}\n{pad}{close_tag}"


# ══════════════════════════════════════════════════════════════════════════════
#  Легковаговик — спільний стан (intrinsic state)
# ══════════════════════════════════════════════════════════════════════════════

class ElementFlyweight:
    """
    Легковаговик — зберігає СПІЛЬНИЙ (незмінний) стан:
    tag, display, closing, css_classes.
    Один екземпляр на унікальну комбінацію цих полів.
    """
    __slots__ = ("tag", "display", "closing", "css_classes")

    def __init__(self, tag: str, display: DisplayType,
                 closing: ClosingType, css_classes: Tuple[str, ...]):
        self.tag = tag
        self.display = display
        self.closing = closing
        self.css_classes = css_classes   # tuple — незмінний


class FlyweightFactory:
    """Фабрика легковаговиків — повертає існуючий або створює новий"""

    _pool: Dict[Tuple, ElementFlyweight] = {}

    @classmethod
    def get(cls, tag: str, display: DisplayType,
            closing: ClosingType, css_classes: List[str]) -> ElementFlyweight:
        key = (tag, display, closing, tuple(sorted(css_classes)))
        if key not in cls._pool:
            cls._pool[key] = ElementFlyweight(tag, display, closing, tuple(sorted(css_classes)))
        return cls._pool[key]

    @classmethod
    def pool_size(cls) -> int:
        return len(cls._pool)

    @classmethod
    def reset(cls) -> None:
        cls._pool.clear()


# ══════════════════════════════════════════════════════════════════════════════
#  LightElementNode з Легковаговиком
# ══════════════════════════════════════════════════════════════════════════════

class FlyweightElementNode(LightNode):
    """
    Елемент з Легковаговиком.
    Зберігає лише ЗОВНІШНІЙ стан (дочірні елементи),
    а спільний стан (tag, display, closing, classes) — у flyweight.
    """
    __slots__ = ("_fw", "children")

    def __init__(self, flyweight: ElementFlyweight):
        self._fw = flyweight                    # посилання — лише 8 байт
        self.children: List[LightNode] = []

    def add(self, node: LightNode) -> "FlyweightElementNode":
        self.children.append(node)
        return self

    def outer_html(self, indent: int = 0) -> str:
        pad = "  " * indent
        classes = (f' class="{" ".join(self._fw.css_classes)}"'
                   if self._fw.css_classes else "")
        open_tag  = f"<{self._fw.tag}{classes}>"
        close_tag = f"</{self._fw.tag}>"
        if not self.children:
            return f"{pad}{open_tag}{close_tag}"
        if len(self.children) == 1 and isinstance(self.children[0], LightTextNode):
            return f"{pad}{open_tag}{self.children[0]._text}{close_tag}"
        inner = "\n".join(c.outer_html(indent+1) for c in self.children)
        return f"{pad}{open_tag}\n{inner}\n{pad}{close_tag}"


# ══════════════════════════════════════════════════════════════════════════════
#  Перетворення тексту книги в HTML
# ══════════════════════════════════════════════════════════════════════════════

def classify_line(line: str, is_first: bool) -> str:
    """Визначає тег для рядка за правилами завдання"""
    if is_first:
        return "h1"
    if len(line.strip()) < 20:
        return "h2"
    if line.startswith((" ", "\t")):
        return "blockquote"
    return "p"


def build_tree_normal(lines: List[str]) -> List[LightElementNode]:
    """Будує дерево БЕЗ Легковаговика"""
    result = []
    for i, line in enumerate(lines):
        raw = line.rstrip()
        if not raw:
            continue
        tag = classify_line(raw, i == 0)
        node = LightElementNode(tag, DisplayType.BLOCK, ClosingType.PAIRED)
        node.add(LightTextNode(raw.strip()))
        result.append(node)
    return result


def build_tree_flyweight(lines: List[str]) -> List[FlyweightElementNode]:
    """Будує дерево З Легковаговиком"""
    FlyweightFactory.reset()
    result = []
    for i, line in enumerate(lines):
        raw = line.rstrip()
        if not raw:
            continue
        tag = classify_line(raw, i == 0)
        fw = FlyweightFactory.get(tag, DisplayType.BLOCK, ClosingType.PAIRED, [])
        node = FlyweightElementNode(fw)
        node.add(LightTextNode(raw.strip()))
        result.append(node)
    return result


def measure_tree(nodes: list) -> int:
    """Підраховує пам'ять дерева у байтах (наближено)"""
    total = 0
    for node in nodes:
        total += sys.getsizeof(node)
        total += sys.getsizeof(node.__dict__) if hasattr(node, "__dict__") else 0
        if hasattr(node, "children"):
            total += sys.getsizeof(node.children)
            for child in node.children:
                total += sys.getsizeof(child)
                if hasattr(child, "__dict__"):
                    total += sys.getsizeof(child.__dict__)
        if hasattr(node, "css_classes"):
            total += sys.getsizeof(node.css_classes)
        if hasattr(node, "tag"):
            total += sys.getsizeof(node.tag)
    return total


# ══════════════════════════════════════════════════════════════════════════════
#  Демонстрація
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 60)
    print("   ЗАВДАННЯ 6: Легковаговик — LightHTML + книга")
    print("=" * 60)

    book_path = "task4_file/romeo_juliet.txt"
    with open(book_path, encoding="utf-8") as f:
        lines = f.readlines()

    print(f"\n  Файл: {book_path}")
    print(f"  Рядків у файлі: {len(lines)}")

    # ── Побудова без Легковаговика ─────────────────────────────────────────
    tree_normal = build_tree_normal(lines)
    mem_normal  = measure_tree(tree_normal)
    print(f"\n>>> БЕЗ Легковаговика:")
    print(f"  Елементів у дереві:  {len(tree_normal)}")
    print(f"  Пам'ять (приблизно): {mem_normal:,} байт ({mem_normal/1024:.1f} КБ)")

    # ── Побудова з Легковаговиком ──────────────────────────────────────────
    tree_fw    = build_tree_flyweight(lines)
    mem_fw     = measure_tree(tree_fw)
    pool_size  = FlyweightFactory.pool_size()

    # Розмір пулу фабрики
    pool_mem = sum(
        sys.getsizeof(fw) for fw in FlyweightFactory._pool.values()
    )

    print(f"\n>>> З Легковаговиком:")
    print(f"  Елементів у дереві:        {len(tree_fw)}")
    print(f"  Унікальних flyweight у пулі: {pool_size} (теги: h1, h2, p, blockquote)")
    print(f"  Пам'ять вузлів:            {mem_fw:,} байт ({mem_fw/1024:.1f} КБ)")
    print(f"  Пам'ять пулу flyweight:    {pool_mem} байт")
    print(f"  Загальна пам'ять:          {mem_fw+pool_mem:,} байт ({(mem_fw+pool_mem)/1024:.1f} КБ)")

    # ── Порівняння ────────────────────────────────────────────────────────
    saving = mem_normal - (mem_fw + pool_mem)
    pct    = saving / mem_normal * 100 if mem_normal else 0
    print(f"\n>>> Економія пам'яті: {saving:,} байт ({pct:.1f}%)")

    # ── Вивід перших 10 елементів HTML ───────────────────────────────────
    print(f"\n>>> Перші 10 рядків HTML (з дерева Flyweight):")
    for node in tree_fw[:10]:
        print(node.outer_html())

    # ── Демонстрація тегів за правилами ───────────────────────────────────
    print(f"\n>>> Розподіл тегів у дереві:")
    from collections import Counter
    tags = Counter()
    for node in tree_fw:
        tags[node._fw.tag] += 1
    for tag, count in sorted(tags.items()):
        print(f"  <{tag}>: {count} елементів")
