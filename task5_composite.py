"""
Завдання 5: Компонувальник (Composite)
Мова розмітки LightHTML
"""
from abc import ABC, abstractmethod
from typing import List, Optional
from enum import Enum


# ══════════════════════════════════════════════════════════════════════════════
#  Перерахування
# ══════════════════════════════════════════════════════════════════════════════

class DisplayType(Enum):
    BLOCK  = "block"
    INLINE = "inline"

class ClosingType(Enum):
    SINGLE = "single"   # <img/>
    PAIRED = "paired"   # <div>...</div>


# ══════════════════════════════════════════════════════════════════════════════
#  Компонент — LightNode
# ══════════════════════════════════════════════════════════════════════════════

class LightNode(ABC):
    """Базовий клас усіх вузлів LightHTML"""

    @abstractmethod
    def outer_html(self, indent: int = 0) -> str: ...

    @abstractmethod
    def inner_html(self, indent: int = 0) -> str: ...

    def __str__(self) -> str:
        return self.outer_html()


# ══════════════════════════════════════════════════════════════════════════════
#  Лист — LightTextNode
# ══════════════════════════════════════════════════════════════════════════════

class LightTextNode(LightNode):
    """Текстовий вузол — може містити лише текст, без дочірніх елементів"""

    def __init__(self, text: str):
        self._text = text

    def outer_html(self, indent: int = 0) -> str:
        return "  " * indent + self._text

    def inner_html(self, indent: int = 0) -> str:
        return self._text


# ══════════════════════════════════════════════════════════════════════════════
#  Компонувальник — LightElementNode
# ══════════════════════════════════════════════════════════════════════════════

class LightElementNode(LightNode):
    """
    Елемент розмітки — може містити будь-які LightNode.
    Зберігає: тег, тип відображення, тип закриття, CSS класи, дочірні елементи.
    """

    def __init__(
        self,
        tag: str,
        display: DisplayType = DisplayType.BLOCK,
        closing: ClosingType = ClosingType.PAIRED,
        css_classes: Optional[List[str]] = None,
    ):
        self._tag = tag
        self._display = display
        self._closing = closing
        self._classes: List[str] = css_classes or []
        self._children: List[LightNode] = []

    # ── Властивості ───────────────────────────────────────────────────────

    @property
    def tag(self) -> str:
        return self._tag

    @property
    def display(self) -> DisplayType:
        return self._display

    @property
    def closing(self) -> ClosingType:
        return self._closing

    @property
    def children_count(self) -> int:
        return len(self._children)

    # ── Управління дочірніми елементами ───────────────────────────────────

    def add(self, node: LightNode) -> "LightElementNode":
        self._children.append(node)
        return self

    def remove(self, node: LightNode) -> None:
        self._children.remove(node)

    # ── Генерація HTML ────────────────────────────────────────────────────

    def _open_tag(self) -> str:
        classes = f' class="{" ".join(self._classes)}"' if self._classes else ""
        if self._closing == ClosingType.SINGLE:
            return f"<{self._tag}{classes}/>"
        return f"<{self._tag}{classes}>"

    def _close_tag(self) -> str:
        return f"</{self._tag}>"

    def inner_html(self, indent: int = 0) -> str:
        pad = "  " * indent
        parts = []
        for child in self._children:
            if isinstance(child, LightTextNode):
                parts.append(pad + child.inner_html())
            else:
                parts.append(child.outer_html(indent))
        return "\n".join(parts)

    def outer_html(self, indent: int = 0) -> str:
        pad = "  " * indent
        if self._closing == ClosingType.SINGLE:
            return pad + self._open_tag()

        if not self._children:
            return f"{pad}{self._open_tag()}{self._close_tag()}"

        # Inline з одним текстовим вузлом — виводимо в один рядок
        if (self._display == DisplayType.INLINE
                and len(self._children) == 1
                and isinstance(self._children[0], LightTextNode)):
            return f"{pad}{self._open_tag()}{self._children[0].inner_html()}{self._close_tag()}"

        inner = self.inner_html(indent + 1)
        return f"{pad}{self._open_tag()}\n{inner}\n{pad}{self._close_tag()}"

    def info(self) -> str:
        return (
            f"Tag: <{self._tag}> | "
            f"Display: {self._display.value} | "
            f"Closing: {self._closing.value} | "
            f"Classes: {self._classes} | "
            f"Children: {self.children_count}"
        )


# ══════════════════════════════════════════════════════════════════════════════
#  Демонстрація — таблиця + список
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 60)
    print("   ЗАВДАННЯ 5: Компонувальник — LightHTML")
    print("=" * 60)

    # ── Структура: HTML-сторінка з таблицею ───────────────────────────────
    print("\n>>> Генерація HTML-таблиці:")

    # Заголовки
    thead_row = LightElementNode("tr", DisplayType.BLOCK, ClosingType.PAIRED)
    for header in ["Ім'я", "Вік", "Місто"]:
        th = LightElementNode("th", DisplayType.INLINE, ClosingType.PAIRED,
                              css_classes=["header-cell"])
        th.add(LightTextNode(header))
        thead_row.add(th)

    thead = LightElementNode("thead", DisplayType.BLOCK, ClosingType.PAIRED)
    thead.add(thead_row)

    # Рядки даних
    data = [
        ("Аліса", "24", "Київ"),
        ("Борис", "30", "Харків"),
        ("Вікторія", "27", "Львів"),
    ]
    tbody = LightElementNode("tbody", DisplayType.BLOCK, ClosingType.PAIRED)
    for name, age, city in data:
        tr = LightElementNode("tr", DisplayType.BLOCK, ClosingType.PAIRED)
        for val in (name, age, city):
            td = LightElementNode("td", DisplayType.INLINE, ClosingType.PAIRED)
            td.add(LightTextNode(val))
            tr.add(td)
        tbody.add(tr)

    table = LightElementNode("table", DisplayType.BLOCK, ClosingType.PAIRED,
                             css_classes=["data-table", "striped"])
    table.add(thead)
    table.add(tbody)

    print(table.outer_html())

    # ── Структура: маркований список ──────────────────────────────────────
    print("\n>>> Генерація маркованого списку:")

    ul = LightElementNode("ul", DisplayType.BLOCK, ClosingType.PAIRED,
                          css_classes=["menu"])
    for item in ["Головна", "Про нас", "Послуги", "Контакти"]:
        li = LightElementNode("li", DisplayType.BLOCK, ClosingType.PAIRED)
        a = LightElementNode("a", DisplayType.INLINE, ClosingType.PAIRED)
        a.add(LightTextNode(item))
        li.add(a)
        ul.add(li)

    print(ul.outer_html())

    # ── img (одиничний тег) ───────────────────────────────────────────────
    print("\n>>> Одиничний тег <img/>:")
    img = LightElementNode("img", DisplayType.INLINE, ClosingType.SINGLE,
                           css_classes=["hero-image"])
    print(img.outer_html())

    # ── Інформація про елементи ───────────────────────────────────────────
    print("\n>>> Інформація про елементи:")
    for node in [table, thead, tbody, ul]:
        print(f"  {node.info()}")
