"""
Character System - Multiple playable characters with unique stats and starting weapons.
"""


class Character:
    """Playable character class."""

    def __init__(self, name, description, color, stats, starting_weapon, portrait=None):
        self.name = name
        self.description = description
        self.color = color
        self.stats = stats  # dict with hp, speed, might, area, etc.
        self.starting_weapon = starting_weapon
        self.portrait = portrait
        self.unlock_condition = None
        self.unlocked = True

    def apply_stats(self, player):
        """Apply character stats to player."""
        for stat, value in self.stats.items():
            if hasattr(player, stat):
                setattr(player, stat, value)


# Character definitions
CHARACTERS = {
    "Imelda": Character(
        name="Imelda Belpaese",
        description="The Sorceress - Starts with Magic Wand",
        color=(150, 100, 255),
        stats={
            "max_health": 100,
            "speed": 200,
            "damage_multiplier": 1.1,
        },
        starting_weapon="Magic Wand",
    ),
    "Pasqualina": Character(
        name="Pasqualina Belpaese",
        description="The Healer - Starts with Runetracer",
        color=(100, 255, 150),
        stats={
            "max_health": 120,
            "speed": 180,
            "health_regen": 1.0,
        },
        starting_weapon="Runetracer",
    ),
    "Gennaro": Character(
        name="Gennaro Belpaese",
        description="The Chef - Starts with Knife",
        color=(255, 150, 100),
        stats={
            "max_health": 110,
            "speed": 210,
            "damage_multiplier": 1.15,
        },
        starting_weapon="Knife",
    ),
    "Antonio": Character(
        name="Antonio Belpaese",
        description="The Brawler - Starts with Axe",
        color=(255, 100, 100),
        stats={
            "max_health": 150,
            "speed": 170,
            "damage_reduction": 0.1,
        },
        starting_weapon="Axe",
    ),
    "Arca": Character(
        name="Arca Ladonna",
        description="The Divina - Starts with King Bible",
        color=(255, 215, 0),
        stats={
            "max_health": 100,
            "speed": 220,
            "critical_chance": 0.15,
        },
        starting_weapon="King Bible",
    ),
    "Christine": Character(
        name="Christine Davain",
        description="The Shadow - Starts with Lightning Orb",
        color=(200, 100, 255),
        stats={
            "max_health": 90,
            "speed": 240,
            "damage_multiplier": 1.2,
        },
        starting_weapon="Lightning Orb",
    ),
    "Lama": Character(
        name="Lama Ladonna",
        description="The Exorcist - Starts with Cross",
        color=(255, 255, 255),
        stats={
            "max_health": 130,
            "speed": 190,
            "critical_damage": 2.5,
        },
        starting_weapon="Cross",
    ),
    "Porta": Character(
        name="Porta Ladonna",
        description="The Gate - Starts with Santa Water",
        color=(100, 200, 255),
        stats={
            "max_health": 140,
            "speed": 175,
            "xp_pickup_range": 120,
        },
        starting_weapon="Santa Water",
    ),
}


class CharacterManager:
    """Manages character selection and unlocks."""

    def __init__(self):
        self.characters = CHARACTERS
        self.selected_character = None
        self.unlocked_characters = ["Imelda"]  # Start with Imelda unlocked

    def select_character(self, char_name):
        """Select a character."""
        if char_name in self.characters and char_name in self.unlocked_characters:
            self.selected_character = self.characters[char_name]
            return True
        return False

    def unlock_character(self, char_name):
        """Unlock a character."""
        if char_name in self.characters and char_name not in self.unlocked_characters:
            self.unlocked_characters.append(char_name)
            return True
        return False

    def get_character_list(self):
        """Get list of all characters with unlock status."""
        result = []
        for name, char in self.characters.items():
            char_copy = Character(
                name=char.name,
                description=char.description,
                color=char.color,
                stats=char.stats,
                starting_weapon=char.starting_weapon,
            )
            char_copy.unlocked = name in self.unlocked_characters
            result.append(char_copy)
        return result
