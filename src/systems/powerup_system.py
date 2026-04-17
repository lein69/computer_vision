"""
Permanent PowerUps - Meta progression system.
Players earn gold coins to buy permanent upgrades.
"""


class PowerUp:
    """Permanent upgrade that persists between runs."""

    def __init__(self, name, description, max_level, cost_per_level, effect, stat_name=None):
        self.name = name
        self.description = description
        self.level = 0
        self.max_level = max_level
        self.cost_per_level = cost_per_level  # list of costs per level
        self.effect = effect
        self.stat_name = stat_name

    def get_current_cost(self):
        """Get cost to upgrade to next level."""
        if self.level >= self.max_level:
            return None
        return self.cost_per_level[self.level]

    def can_upgrade(self, coins):
        """Check if player can afford upgrade."""
        cost = self.get_current_cost()
        return cost is not None and coins >= cost

    def upgrade(self, coins):
        """Attempt to upgrade. Returns True if successful."""
        if not self.can_upgrade(coins):
            return False

        cost = self.get_current_cost()
        self.level += 1
        return True

    def apply_effect(self, base_value):
        """Get modified value based on upgrade level."""
        if self.level == 0:
            return base_value

        # Each level adds percentage bonus
        bonus = self.level * self.effect
        return base_value * (1 + bonus)


# Define all permanent PowerUps
POWERUPS = {
    "max_health": PowerUp(
        name="Max Health",
        description="+10 Max HP per level",
        max_level=10,
        cost_per_level=[100, 200, 400, 800, 1600, 3200, 6400, 12800, 25600, 51200],
        effect=0.1,  # +10% per level
        stat_name="max_health"
    ),
    "recovery": PowerUp(
        name="Recovery",
        description="+0.5 HP/sec per level",
        max_level=5,
        cost_per_level=[200, 400, 800, 1600, 3200],
        effect=0.5,
        stat_name="health_regen"
    ),
    "armor": PowerUp(
        name="Armor",
        description="+1 Armor per level",
        max_level=10,
        cost_per_level=[150, 300, 600, 1200, 2400, 4800, 9600, 19200, 38400, 76800],
        effect=0.05,  # +5% damage reduction per level
        stat_name="damage_reduction"
    ),
    "might": PowerUp(
        name="Might",
        description="+10% Damage per level",
        max_level=10,
        cost_per_level=[200, 400, 800, 1600, 3200, 6400, 12800, 25600, 51200, 102400],
        effect=0.1,
        stat_name="damage_multiplier"
    ),
    "area": PowerUp(
        name="Area",
        description="+10% Area per level",
        max_level=10,
        cost_per_level=[200, 400, 800, 1600, 3200, 6400, 12800, 25600, 51200, 102400],
        effect=0.1,
        stat_name="explosion_radius"
    ),
    "duration": PowerUp(
        name="Duration",
        description="+10% Duration per level",
        max_level=10,
        cost_per_level=[200, 400, 800, 1600, 3200, 6400, 12800, 25600, 51200, 102400],
        effect=0.1,
        stat_name="projectile_duration"
    ),
    "speed": PowerUp(
        name="Move Speed",
        description="+10% Move Speed per level",
        max_level=10,
        cost_per_level=[100, 200, 400, 800, 1600, 3200, 6400, 12800, 25600, 51200],
        effect=0.1,
        stat_name="speed"
    ),
    "magnet": PowerUp(
        name="Magnet",
        description="+20 Pickup Range per level",
        max_level=10,
        cost_per_level=[100, 200, 400, 800, 1600, 3200, 6400, 12800, 25600, 51200],
        effect=20,
        stat_name="xp_pickup_range"
    ),
    "growth": PowerUp(
        name="Growth",
        description="+10% XP Gain per level",
        max_level=10,
        cost_per_level=[200, 400, 800, 1600, 3200, 6400, 12800, 25600, 51200, 102400],
        effect=0.1,
        stat_name="xp_multiplier"
    ),
    "luck": PowerUp(
        name="Luck",
        description="+10% Critical Chance per level",
        max_level=10,
        cost_per_level=[300, 600, 1200, 2400, 4800, 9600, 19200, 38400, 76800, 153600],
        effect=0.1,
        stat_name="critical_chance"
    ),
    "greed": PowerUp(
        name="Greed",
        description="+10% Gold Gain per level",
        max_level=10,
        cost_per_level=[200, 400, 800, 1600, 3200, 6400, 12800, 25600, 51200, 102400],
        effect=0.1,
        stat_name="coin_multiplier"
    ),
    "curse": PowerUp(
        name="Curse",
        description="+10% Enemy HP but +15% XP per level",
        max_level=10,
        cost_per_level=[100, 200, 400, 800, 1600, 3200, 6400, 12800, 25600, 51200],
        effect=0.15,  # +15% XP per level
        stat_name="curse_xp_bonus"
    ),
    "revival": PowerUp(
        name="Revival",
        description="Revive once on death",
        max_level=2,
        cost_per_level=[5000, 20000],
        effect=1,
        stat_name="revives"
    ),
}


class PowerUpManager:
    """Manages permanent PowerUps."""

    def __init__(self):
        self.powerups = POWERUPS
        self.coins = 0
        self.total_coins_earned = 0

    def add_coins(self, amount):
        """Add coins to player's balance."""
        self.coins += amount
        self.total_coins_earned += amount

    def spend_coins(self, amount):
        """Spend coins. Returns True if successful."""
        if self.coins >= amount:
            self.coins -= amount
            return True
        return False

    def upgrade_powerup(self, powerup_name, player_coins):
        """
        Attempt to upgrade a powerup.

        Args:
            powerup_name: Name of powerup to upgrade
            player_coins: Player's current coins

        Returns:
            tuple: (success, remaining_coins)
        """
        if powerup_name not in self.powerups:
            return False, player_coins

        powerup = self.powerups[powerup_name]
        cost = powerup.get_current_cost()

        if cost is None:
            return False, player_coins  # Already max level

        if player_coins < cost:
            return False, player_coins  # Not enough coins

        # Purchase upgrade
        player_coins -= cost
        powerup.upgrade(player_coins)

        return True, player_coins

    def apply_all_powerups(self, player):
        """Apply all purchased powerups to player."""
        for name, powerup in self.powerups.items():
            if powerup.level > 0 and hasattr(player, powerup.stat_name):
                current_value = getattr(player, powerup.stat_name)
                new_value = powerup.apply_effect(current_value)
                setattr(player, powerup.stat_name, new_value)

    def get_total_bonus(self):
        """Get total bonus percentage from all powerups."""
        total_bonus = 0
        for powerup in self.powerups.values():
            total_bonus += powerup.level * powerup.effect * 100
        return total_bonus

    def save_progress(self):
        """Save PowerUp progress to file."""
        import json
        data = {
            'coins': self.coins,
            'total_coins_earned': self.total_coins_earned,
            'powerups': {
                name: p.level for name, p in self.powerups.items()
            }
        }
        try:
            with open('powerups_save.json', 'w') as f:
                json.dump(data, f)
            return True
        except:
            return False

    def load_progress(self):
        """Load PowerUp progress from file."""
        import json
        import os
        if not os.path.exists('powerups_save.json'):
            return False

        try:
            with open('powerups_save.json', 'r') as f:
                data = json.load(f)

            self.coins = data.get('coins', 0)
            self.total_coins_earned = data.get('total_coins_earned', 0)

            for name, level in data.get('powerups', {}).items():
                if name in self.powerups:
                    self.powerups[name].level = level

            return True
        except:
            return False
