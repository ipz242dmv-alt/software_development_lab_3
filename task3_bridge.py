"""
Завдання 3: Міст (Bridge)
Графічний редактор: фігури × рендерери
"""
from abc import ABC, abstractmethod
import math


# ══════════════════════════════════════════════════════════════════════════════
#  Реалізація (Implementation) — рендерери
# ══════════════════════════════════════════════════════════════════════════════

class Renderer(ABC):
    """Абстракція рендерера — незалежна ієрархія"""

    @abstractmethod
    def render_circle(self, x: float, y: float, radius: float) -> None: ...

    @abstractmethod
    def render_square(self, x: float, y: float, side: float) -> None: ...

    @abstractmethod
    def render_triangle(self, x1: float, y1: float,
                        x2: float, y2: float,
                        x3: float, y3: float) -> None: ...

    @abstractmethod
    def renderer_name(self) -> str: ...


class VectorRenderer(Renderer):
    """Векторний рендерер — малює через математичні формули"""

    def renderer_name(self) -> str:
        return "Vector"

    def render_circle(self, x, y, radius):
        print(f"  [Vector] Drawing Circle as lines: center=({x},{y}), r={radius}, "
              f"area={math.pi*radius**2:.2f}, circumference={2*math.pi*radius:.2f}")

    def render_square(self, x, y, side):
        print(f"  [Vector] Drawing Square as lines: origin=({x},{y}), side={side}, "
              f"area={side**2:.2f}, perimeter={4*side:.2f}")

    def render_triangle(self, x1, y1, x2, y2, x3, y3):
        # Площа за формулою Герона
        a = math.hypot(x2-x1, y2-y1)
        b = math.hypot(x3-x2, y3-y2)
        c = math.hypot(x1-x3, y1-y3)
        s = (a + b + c) / 2
        area = math.sqrt(max(s*(s-a)*(s-b)*(s-c), 0))
        print(f"  [Vector] Drawing Triangle as lines: "
              f"pts=({x1},{y1})-({x2},{y2})-({x3},{y3}), area={area:.2f}")


class RasterRenderer(Renderer):
    """Растровий рендерер — малює через пікселі"""

    def renderer_name(self) -> str:
        return "Raster"

    def render_circle(self, x, y, radius):
        pixels = int(math.pi * radius ** 2)
        print(f"  [Raster] Drawing Circle as pixels: center=({x},{y}), r={radius}, "
              f"~{pixels} pixels filled")

    def render_square(self, x, y, side):
        pixels = int(side ** 2)
        print(f"  [Raster] Drawing Square as pixels: origin=({x},{y}), side={side}, "
              f"{pixels} pixels filled")

    def render_triangle(self, x1, y1, x2, y2, x3, y3):
        a = math.hypot(x2-x1, y2-y1)
        b = math.hypot(x3-x2, y3-y2)
        c = math.hypot(x1-x3, y1-y3)
        s = (a + b + c) / 2
        area = math.sqrt(max(s*(s-a)*(s-b)*(s-c), 0))
        print(f"  [Raster] Drawing Triangle as pixels: "
              f"pts=({x1},{y1})-({x2},{y2})-({x3},{y3}), ~{int(area)} pixels filled")


# ══════════════════════════════════════════════════════════════════════════════
#  Абстракція — Shape (Міст)
# ══════════════════════════════════════════════════════════════════════════════

class Shape(ABC):
    """
    Абстракція фігури.
    Містить посилання на реалізацію (Renderer) — «міст».
    """

    def __init__(self, renderer: Renderer):
        self._renderer = renderer   # ← міст до реалізації

    @abstractmethod
    def draw(self) -> None: ...

    @abstractmethod
    def resize(self, factor: float) -> None: ...

    def set_renderer(self, renderer: Renderer) -> None:
        """Дозволяє змінити рендерер під час виконання"""
        self._renderer = renderer


# ══════════════════════════════════════════════════════════════════════════════
#  Уточнені абстракції — конкретні фігури
# ══════════════════════════════════════════════════════════════════════════════

class Circle(Shape):
    def __init__(self, renderer: Renderer, x: float, y: float, radius: float):
        super().__init__(renderer)
        self.x, self.y, self.radius = x, y, radius

    def draw(self) -> None:
        print(f"  Circle.draw() → [{self._renderer.renderer_name()} Renderer]")
        self._renderer.render_circle(self.x, self.y, self.radius)

    def resize(self, factor: float) -> None:
        self.radius *= factor


class Square(Shape):
    def __init__(self, renderer: Renderer, x: float, y: float, side: float):
        super().__init__(renderer)
        self.x, self.y, self.side = x, y, side

    def draw(self) -> None:
        print(f"  Square.draw() → [{self._renderer.renderer_name()} Renderer]")
        self._renderer.render_square(self.x, self.y, self.side)

    def resize(self, factor: float) -> None:
        self.side *= factor


class Triangle(Shape):
    def __init__(self, renderer: Renderer,
                 x1: float, y1: float,
                 x2: float, y2: float,
                 x3: float, y3: float):
        super().__init__(renderer)
        self.pts = [(x1, y1), (x2, y2), (x3, y3)]

    def draw(self) -> None:
        print(f"  Triangle.draw() → [{self._renderer.renderer_name()} Renderer]")
        (x1,y1),(x2,y2),(x3,y3) = self.pts
        self._renderer.render_triangle(x1, y1, x2, y2, x3, y3)

    def resize(self, factor: float) -> None:
        self.pts = [(x*factor, y*factor) for x, y in self.pts]


# ══════════════════════════════════════════════════════════════════════════════
#  Демонстрація
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 60)
    print("   ЗАВДАННЯ 3: Міст — Фігури × Рендерери")
    print("=" * 60)

    vector = VectorRenderer()
    raster = RasterRenderer()

    shapes_vector = [
        Circle(vector,   0, 0, 5),
        Square(vector,   2, 3, 4),
        Triangle(vector, 0, 0, 5, 0, 2.5, 4),
    ]
    shapes_raster = [
        Circle(raster,   0, 0, 5),
        Square(raster,   2, 3, 4),
        Triangle(raster, 0, 0, 5, 0, 2.5, 4),
    ]

    print("\n>>> Векторний рендеринг:")
    for s in shapes_vector:
        s.draw()

    print("\n>>> Растровий рендеринг:")
    for s in shapes_raster:
        s.draw()

    # ── Зміна рендерера під час виконання ─────────────────────────────────
    print("\n>>> Зміна рендерера під час виконання (Vector → Raster):")
    circle = Circle(vector, 10, 10, 7)
    print("  Спочатку — Vector:")
    circle.draw()
    circle.set_renderer(raster)
    print("  Після set_renderer(raster):")
    circle.draw()

    # ── Resize ────────────────────────────────────────────────────────────
    print("\n>>> Resize фігури (×2) та перемалювання:")
    sq = Square(vector, 0, 0, 3)
    sq.draw()
    sq.resize(2)
    print("  Після resize(2):")
    sq.draw()
