"""
Arcana System - Tarot cards that give powerful passive bonuses.
22 Arcana cards inspired by Vampire Survivors.
"""

import random


class ArcanaCard:
    """Arcana card with passive bonus."""

    def __init__(self, name, number, description, effect, color):
        self.name = name
        self.number = number  # I-XXI + 0
        self.description = description
        self.effect = effect  # function to apply effect
        self.color = color
        self.selected = False


# Define all 22 Arcana cards
ARCARA_CARDS = [
    ArcanaCard(
        "The Fool", 0,
        "+10% Might, +10% Area",
        lambda p: setattr(p, 'damage_multiplier', p.damage_multiplier * 1.1),
        (255, 255, 200)
    ),
    ArcanaCard(
        "The Magician", "I",
        "+20% Projectile Speed, +1 Amount",
        lambda p: setattr(p, 'projectile_count_bonus', p.projectile_count_bonus + 1),
        (255, 200, 100)
    ),
    ArcanaCard(
        "The High Priestess", "II",
        "+20% Duration, +10% Area",
        lambda p: None,  # Duration handled in weapon system
        (150, 150, 255)
    ),
    ArcanaCard(
        "The Empress", "III",
        "+20% Max HP, +1 Recovery",
        lambda p: setattr(p, 'max_health', p.max_health * 1.2),
        (100, 255, 100)
    ),
    ArcanaCard(
        "The Emperor", "IV",
        "+20% Armor, +10% Damage Reduction",
        lambda p: setattr(p, 'damage_reduction', min(0.75, p.damage_reduction + 0.1)),
        (200, 200, 200)
    ),
    ArcanaCard(
        "The Hierophant", "V",
        "+10% Might, +10% Projectile Speed",
        lambda p: setattr(p, 'damage_multiplier', p.damage_multiplier * 1.1),
        (255, 215, 0)
    ),
    ArcanaCard(
        "The Lovers", "VI",
        "+1 Recovery, +10% Move Speed",
        lambda p: setattr(p, 'health_regen', getattr(p, 'health_regen', 0) + 1),
        (255, 100, 150)
    ),
    ArcanaCard(
        "The Chariot", "VII",
        "+20% Move Speed, +10% Might",
        lambda p: setattr(p, 'speed', p.speed * 1.2),
        (255, 150, 50)
    ),
    ArcanaCard(
        "Strength", "VIII",
        "+10% Might per level, +5% Critical",
        lambda p: setattr(p, 'critical_chance', p.critical_chance + 0.05),
        (255, 100, 50)
    ),
    ArcanaCard(
        "The Hermit", "IX",
        "+20% XP Gain, +10% Magnet",
        lambda p: setattr(p, 'xp_pickup_range', getattr(p, 'xp_pickup_range', 100) + 20),
        (150, 200, 150)
    ),
    ArcanaCard(
        "Wheel of Fortune", "X",
        "+10% Luck, Random bonuses on level up",
        lambda p: setattr(p, 'critical_chance', p.critical_chance + 0.1),
        (200, 150, 255)
    ),
    ArcanaCard(
        "Justice", "XI",
        "+10% Might, +10% Area",
        lambda p: setattr(p, 'damage_multiplier', p.damage_multiplier * 1.1),
        (100, 200, 255)
    ),
    ArcanaCard(
        "The Hanged Man", "XII",
        "+20% Might, -10% Move Speed",
        lambda p: setattr(p, 'damage_multiplier', p.damage_multiplier * 1.2),
        (150, 100, 50)
    ),
    ArcanaCard(
        "Death", "XIII",
        "+50% Might, Enemies drop 50% less XP",
        lambda p: setattr(p, 'damage_multiplier', p.damage_multiplier * 1.5),
        (50, 50, 50)
    ),
    ArcanaCard(
        "Temperance", "XIV",
        "+20% Duration, +10% Recovery",
        lambda p: setattr(p, 'health_regen', getattr(p, 'health_regen', 0) + 0.5),
        (100, 255, 200)
    ),
    ArcanaCard(
        "The Devil", "XV",
        "+30% Might, +10% Curse",
        lambda p: setattr(p, 'damage_multiplier', p.damage_multiplier * 1.3),
        (200, 50, 50)
    ),
    ArcanaCard(
        "The Tower", "XVI",
        "+100% Might, -20% Armor",
        lambda p: setattr(p, 'damage_multiplier', p.damage_multiplier * 2.0),
        (255, 100, 0)
    ),
    ArcanaCard(
        "The Star", "XVII",
        "+20% XP Gain, +1 Recovery",
        lambda p: setattr(p, 'health_regen', getattr(p, 'health_regen', 0) + 1),
        (200, 200, 255)
    ),
    ArcanaCard(
        "The Moon", "XVIII",
        "+20% Might, +20% Move Speed",
        lambda p: setattr(p, 'speed', p.speed * 1.2),
        (150, 150, 200)
    ),
    ArcanaCard(
        "The Sun", "XIX",
        "+30% Might, +20% Area, +10% Move Speed",
        lambda p: setattr(p, 'damage_multiplier', p.damage_multiplier * 1.3),
        (255, 255, 100)
    ),
    ArcanaCard(
        "Judgement", "XX",
        "Revive once on death with 50% HP",
        lambda p: setattr(p, 'revive_once', True),
        (255, 255, 255)
    ),
    ArcanaCard(
        "The World", "XXI",
        "+20% All Stats",
        lambda p: setattr(p, 'damage_multiplier', p.damage_multiplier * 1.2),
        (100, 255, 100)
    ),
]


class ArcanaManager:
    """Manages Arcana card selection."""

    def __init__(self):
        self.cards = ARCARA_CARDS
        self.selected_cards = []
        self.max_cards = 3  # Can select up to 3 cards

    def select_arcana(self, card_index):
        """Select an Arcana card."""
        if len(self.selected_cards) >= self.max_cards:
            return False

        if card_index < 0 or card_index >= len(self.cards):
            return False

        card = self.cards[card_index]
        if card in self.selected_cards:
            return False

        self.selected_cards.append(card)
        card.selected = True
        return True

    def apply_selected_arcana(self, player):
        """Apply all selected Arcana effects to player."""
        for card in self.selected_cards:
            card.effect(player)

    def get_random_choices(self, count=3):
        """Get random Arcana choices for selection."""
        available = [c for c in self.cards if c not in self.selected_cards]
        if len(available) <= count:
            return available
        return random.sample(available, count)

    def get_arcana_choice_card(self, card):
        """Create a level-up choice card for Arcana."""
        return {
            "name": f"{card.number} - {card.name}",
            "description": card.description,
            "icon_type": "arcana",
            "color": card.color,
            "arcana": card,
            "is_arcana": True,
        }
