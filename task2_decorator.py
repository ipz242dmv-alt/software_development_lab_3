"""
Завдання 2: Декоратор (Decorator)
RPG герої з інвентарем у вигляді декораторів
"""
from abc import ABC, abstractmethod
from typing import List


# ══════════════════════════════════════════════════════════════════════════════
#  Компонент — базовий герой
# ══════════════════════════════════════════════════════════════════════════════

class Hero(ABC):
    """Спільний інтерфейс героїв"""

    @abstractmethod
    def get_name(self) -> str: ...

    @abstractmethod
    def get_attack(self) -> int: ...

    @abstractmethod
    def get_defense(self) -> int: ...

    @abstractmethod
    def get_hp(self) -> int: ...

    @abstractmethod
    def get_description(self) -> str: ...

    def stats(self) -> str:
        return (
            f"  ⚔  Атака:   {self.get_attack()}\n"
            f"  🛡  Захист:  {self.get_defense()}\n"
            f"  ❤  HP:      {self.get_hp()}\n"
            f"  📋 Опис:    {self.get_description()}"
        )

    def __str__(self) -> str:
        return f"[{self.__class__.__name__}] {self.get_name()}\n{self.stats()}"


# ══════════════════════════════════════════════════════════════════════════════
#  Конкретні герої
# ══════════════════════════════════════════════════════════════════════════════

class Warrior(Hero):
    def get_name(self)        -> str: return "Воїн"
    def get_attack(self)      -> int: return 15
    def get_defense(self)     -> int: return 10
    def get_hp(self)          -> int: return 120
    def get_description(self) -> str: return "Відважний воїн у бою"


class Mage(Hero):
    def get_name(self)        -> str: return "Маг"
    def get_attack(self)      -> int: return 25
    def get_defense(self)     -> int: return 4
    def get_hp(self)          -> int: return 70
    def get_description(self) -> str: return "Майстер магічних мистецтв"


class Paladin(Hero):
    def get_name(self)        -> str: return "Паладін"
    def get_attack(self)      -> int: return 12
    def get_defense(self)     -> int: return 15
    def get_hp(self)          -> int: return 100
    def get_description(self) -> str: return "Святий захисник світла"


# ══════════════════════════════════════════════════════════════════════════════
#  Базовий декоратор інвентарю
# ══════════════════════════════════════════════════════════════════════════════

class InventoryDecorator(Hero, ABC):
    """Базовий декоратор — обгортає будь-якого Hero"""

    def __init__(self, hero: Hero):
        self._hero = hero

    # За замовчуванням делегує базовому герою
    def get_name(self)        -> str: return self._hero.get_name()
    def get_attack(self)      -> int: return self._hero.get_attack()
    def get_defense(self)     -> int: return self._hero.get_defense()
    def get_hp(self)          -> int: return self._hero.get_hp()
    def get_description(self) -> str: return self._hero.get_description()


# ══════════════════════════════════════════════════════════════════════════════
#  Конкретні декоратори — Зброя
# ══════════════════════════════════════════════════════════════════════════════

class IronSword(InventoryDecorator):
    """Залізний меч: +8 атаки"""
    def get_name(self)    -> str: return self._hero.get_name() + " [Залізний меч]"
    def get_attack(self)  -> int: return self._hero.get_attack() + 8
    def get_description(self) -> str:
        return self._hero.get_description() + ", озброєний залізним мечем"


class MagicStaff(InventoryDecorator):
    """Магічний посох: +15 атаки, +5 HP"""
    def get_name(self)    -> str: return self._hero.get_name() + " [Магічний посох]"
    def get_attack(self)  -> int: return self._hero.get_attack() + 15
    def get_hp(self)      -> int: return self._hero.get_hp() + 5
    def get_description(self) -> str:
        return self._hero.get_description() + ", з магічним посохом у руках"


class HolyMace(InventoryDecorator):
    """Священна булава: +10 атаки, +5 захисту"""
    def get_name(self)    -> str: return self._hero.get_name() + " [Священна булава]"
    def get_attack(self)  -> int: return self._hero.get_attack() + 10
    def get_defense(self) -> int: return self._hero.get_defense() + 5
    def get_description(self) -> str:
        return self._hero.get_description() + ", що тримає священну булаву"


# ══════════════════════════════════════════════════════════════════════════════
#  Конкретні декоратори — Одяг
# ══════════════════════════════════════════════════════════════════════════════

class ChainArmor(InventoryDecorator):
    """Кольчуга: +12 захисту"""
    def get_name(self)     -> str: return self._hero.get_name() + " [Кольчуга]"
    def get_defense(self)  -> int: return self._hero.get_defense() + 12
    def get_description(self) -> str:
        return self._hero.get_description() + ", захищений кольчугою"


class MageRobe(InventoryDecorator):
    """Мантія мага: +20 атаки, -2 захисту"""
    def get_name(self)    -> str: return self._hero.get_name() + " [Мантія мага]"
    def get_attack(self)  -> int: return self._hero.get_attack() + 20
    def get_defense(self) -> int: return self._hero.get_defense() - 2
    def get_description(self) -> str:
        return self._hero.get_description() + ", в мантії мага"


class HolyShield(InventoryDecorator):
    """Щит паладіна: +20 захисту, +30 HP"""
    def get_name(self)    -> str: return self._hero.get_name() + " [Щит паладіна]"
    def get_defense(self) -> int: return self._hero.get_defense() + 20
    def get_hp(self)      -> int: return self._hero.get_hp() + 30
    def get_description(self) -> str:
        return self._hero.get_description() + ", що тримає Щит паладіна"


# ══════════════════════════════════════════════════════════════════════════════
#  Конкретні декоратори — Артефакти
# ══════════════════════════════════════════════════════════════════════════════

class AmuletOfStrength(InventoryDecorator):
    """Амулет сили: +5 атаки, +5 захисту"""
    def get_name(self)    -> str: return self._hero.get_name() + " [Амулет сили]"
    def get_attack(self)  -> int: return self._hero.get_attack() + 5
    def get_defense(self) -> int: return self._hero.get_defense() + 5
    def get_description(self) -> str:
        return self._hero.get_description() + " + Амулет сили"


class RingOfLife(InventoryDecorator):
    """Кільце життя: +50 HP"""
    def get_name(self)  -> str: return self._hero.get_name() + " [Кільце життя]"
    def get_hp(self)    -> int: return self._hero.get_hp() + 50
    def get_description(self) -> str:
        return self._hero.get_description() + " + Кільце життя"


class CloakOfShadows(InventoryDecorator):
    """Плащ тіней: +10 атаки, +10 захисту"""
    def get_name(self)    -> str: return self._hero.get_name() + " [Плащ тіней]"
    def get_attack(self)  -> int: return self._hero.get_attack() + 10
    def get_defense(self) -> int: return self._hero.get_defense() + 10
    def get_description(self) -> str:
        return self._hero.get_description() + " + Плащ тіней"


# ══════════════════════════════════════════════════════════════════════════════
#  Демонстрація
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 60)
    print("   ЗАВДАННЯ 2: Декоратор — RPG Герої з інвентарем")
    print("=" * 60)

    # ── Базові герої ──────────────────────────────────────────────────────
    print("\n>>> Базові герої (без спорядження):")
    for hero in [Warrior(), Mage(), Paladin()]:
        print(f"\n{hero}")

    # ── Воїн з декількома предметами ─────────────────────────────────────
    print("\n" + "─" * 60)
    print(">>> Воїн з повним спорядженням (декілька декораторів):")
    warrior = Warrior()
    warrior = IronSword(warrior)       # зброя
    warrior = ChainArmor(warrior)      # одяг
    warrior = AmuletOfStrength(warrior) # артефакт
    warrior = RingOfLife(warrior)       # ще один артефакт
    print(f"\n{warrior}")

    # ── Маг з подвійним підсиленням ───────────────────────────────────────
    print("\n" + "─" * 60)
    print(">>> Маг з магічним посохом, мантією і двома артефактами:")
    mage = Mage()
    mage = MagicStaff(mage)
    mage = MageRobe(mage)
    mage = CloakOfShadows(mage)
    mage = RingOfLife(mage)
    print(f"\n{mage}")

    # ── Паладін — танк ────────────────────────────────────────────────────
    print("\n" + "─" * 60)
    print(">>> Паладін-танк (максимальний захист):")
    paladin = Paladin()
    paladin = HolyMace(paladin)
    paladin = HolyShield(paladin)
    paladin = ChainArmor(paladin)
    paladin = AmuletOfStrength(paladin)
    paladin = RingOfLife(paladin)
    print(f"\n{paladin}")

    # ── Два однакових предмети на одному герої ────────────────────────────
    print("\n" + "─" * 60)
    print(">>> Воїн з двома кільцями життя (кілька екземплярів одного декоратора):")
    w2 = Warrior()
    w2 = RingOfLife(w2)
    w2 = RingOfLife(w2)   # два однакових!
    w2 = IronSword(w2)
    print(f"\n{w2}")
