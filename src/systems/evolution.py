"""
Evolution System - Handles weapon evolutions.
Weapons can evolve when max level + required passive item is owned.
"""


class EvolutionSystem:
    """Manages weapon evolution combinations."""

    # Evolution recipes: weapon_name -> (evolved_name, required_passive, evolved_stats)
    EVOLUTIONS = {
        # Original VS evolutions
        "Magic Wand": {
            "evolved_name": "Holy Wand",
            "required_passive": "Empty Tome",
            "stats": {
                "damage": 1.5,
                "fire_rate": 1.3,
                "projectile_count_bonus": 2,
            },
            "description": "Fires faster with more projectiles"
        },
        "Axe": {
            "evolved_name": "Death Spiral",
            "required_passive": "Candelabrador",
            "stats": {
                "damage": 1.6,
                "projectile_radius": 1.5,
                "projectile_speed": 1.2,
            },
            "description": "Larger, slower, more damage"
        },
        "Cross": {
            "evolved_name": "Heaven Sword",
            "required_passive": "Clover",
            "stats": {
                "damage": 1.5,
                "projectile_speed": 1.3,
                "piercing": True,
            },
            "description": "Pierces through enemies with critical hits"
        },
        "King Bible": {
            "evolved_name": "Unholy Vespers",
            "required_passive": "Clover",
            "stats": {
                "damage": 1.4,
                "projectile_count_bonus": 2,
                "duration": 1.5,
            },
            "description": "More bibles orbiting with higher damage"
        },
        "Fireball": {
            "evolved_name": "Hellfire",
            "required_passive": "Spinach",
            "stats": {
                "damage": 1.5,
                "projectile_radius": 1.4,
                "fire_dot": 1.5,
                "fire_duration": 4.0,
            },
            "description": "Bigger fireballs with stronger DOT"
        },
        "Lightning Orb": {
            "evolved_name": "Thunder Loop",
            "required_passive": "Candelabrador",
            "stats": {
                "damage": 1.4,
                "chain_count": 3,
                "chain_range": 150,
            },
            "description": "More chain lightning with longer range"
        },
        "Ice Shard": {
            "evolved_name": "Ice Storm",
            "required_passive": "Spellbinder",
            "stats": {
                "fire_rate": 1.5,
                "projectile_count_bonus": 2,
                "ice_slow": 1.5,
                "ice_slow_duration": 3.0,
            },
            "description": "Faster barrage with stronger slow"
        },
        "Knife": {
            "evolved_name": "Thousand Edge",
            "required_passive": "Bracer",
            "stats": {
                "fire_rate": 2.0,
                "piercing": True,
                "projectile_speed": 1.5,
            },
            "description": "Extremely fast piercing knives"
        },
        "Santa Water": {
            "evolved_name": "La Borra",
            "required_passive": "Candelabrador",
            "stats": {
                "damage": 1.5,
                "area_radius": 1.5,
                "duration": 1.5,
            },
            "description": "Larger holy water zones lasting longer"
        },
        "Garlic": {
            "evolved_name": "Soul Eater",
            "required_passive": "Pummarola",
            "stats": {
                "aura_damage": 2.0,
                "aura_radius": 1.4,
                "lifesteal": True,
            },
            "description": "Stronger aura with lifesteal"
        },
        "Runetracer": {
            "evolved_name": "NO FUTURE",
            "required_passive": "Armor",
            "stats": {
                "damage": 1.5,
                "pierce_count": 3,
                "projectile_speed": 1.3,
            },
            "description": "Piercing bullets that explode on hit"
        },
    }

    def __init__(self):
        self.evolutions_unlocked = []
        self.pending_evolutions = []  # Weapons ready to evolve

    def check_evolution_available(self, weapon_name, owned_passives):
        """
        Check if a weapon can evolve.

        Args:
            weapon_name: Name of the weapon
            owned_passives: List of owned passive item names

        Returns:
            dict or None: Evolution info if available, None otherwise
        """
        if weapon_name not in self.EVOLUTIONS:
            return None

        evolution = self.EVOLUTIONS[weapon_name]
        required_passive = evolution["required_passive"]

        if required_passive in owned_passives:
            return {
                "weapon": weapon_name,
                "evolved_name": evolution["evolved_name"],
                "required_passive": required_passive,
                "description": evolution["description"],
            }
        return None

    def apply_evolution(self, weapon, weapon_manager, player):
        """
        Apply evolution to a weapon.

        Args:
            weapon: The weapon to evolve
            weapon_manager: WeaponManager instance
            player: Player instance

        Returns:
            bool: True if evolution was successful
        """
        weapon_name = weapon.name

        if weapon_name not in self.EVOLUTIONS:
            return False

        evolution = self.EVOLUTIONS[weapon_name]
        stats = evolution["stats"]

        # Apply evolution stats
        weapon.damage *= stats.get("damage", 1.0)
        weapon.fire_rate *= stats.get("fire_rate", 1.0)
        weapon.projectile_speed *= stats.get("projectile_speed", 1.0)
        weapon.projectile_radius *= stats.get("projectile_radius", 1.0)
        weapon.projectile_color = self._get_evolved_color(weapon_name)

        # Apply special evolution effects
        if "piercing" in stats:
            weapon.piercing = stats["piercing"]

        if "pierce_count" in stats:
            weapon.max_pierces = stats["pierce_count"]

        if "duration" in stats:
            weapon.projectile_duration *= stats["duration"]

        # Apply to player stats
        if "projectile_count_bonus" in stats:
            player.projectile_count_bonus += stats["projectile_count_bonus"]

        if "chain_count" in stats:
            player.chain_count = stats["chain_count"]

        if "chain_range" in stats:
            player.chain_range = stats["chain_range"]

        if "fire_dot" in stats:
            player.fire_damage *= stats["fire_dot"]

        if "fire_duration" in stats:
            player.slow_duration = stats["fire_duration"]

        if "ice_slow" in stats:
            player.slow_amount = stats["ice_slow"]

        if "ice_slow_duration" in stats:
            player.slow_duration = stats["ice_slow_duration"]

        if "aura_damage" in stats:
            player.aura_damage *= stats["aura_damage"]

        if "aura_radius" in stats:
            player.aura_radius *= stats["aura_radius"]

        if "area_radius" in stats:
            player.explosion_radius *= stats["area_radius"]

        # Mark as evolved
        weapon.evolved = True
        weapon.original_name = weapon_name
        weapon.name = evolution["evolved_name"]

        self.evolutions_unlocked.append(weapon_name)

        return True

    def _get_evolved_color(self, weapon_name):
        """Get color for evolved weapon projectiles."""
        evolved_colors = {
            "Magic Wand": (255, 255, 150),  # Brighter yellow
            "Axe": (200, 50, 50),  # Dark red
            "Cross": (255, 215, 0),  # Gold
            "King Bible": (200, 150, 255),  # Purple
            "Fireball": (255, 80, 20),  # Brighter orange
            "Lightning Orb": (255, 255, 50),  # Bright yellow
            "Ice Shard": (100, 200, 255),  # Brighter blue
            "Knife": (255, 200, 200),  # White-pink
            "Santa Water": (100, 255, 100),  # Bright green
            "Garlic": (200, 255, 100),  # Yellow-green
            "Runetracer": (255, 100, 255),  # Purple
        }
        return evolved_colors.get(weapon_name, (255, 255, 255))

    def get_evolution_choice_card(self, evolution_info):
        """Create a level-up choice card for evolution."""
        return {
            "name": f"{evolution_info['evolved_name']}",
            "description": f"Evolve {evolution_info['weapon']}!\n{evolution_info['description']}",
            "icon_type": "evolution",
            "color": (255, 215, 0),  # Gold
            "evolution": evolution_info,
            "is_evolution": True,
        }
