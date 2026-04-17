"""
Treasure Chest System - Handles chest drops and rewards.
"""

import random


class TreasureChest:
    """Treasure chest that drops from bosses."""

    CHEST_TYPES = ["bronze", "silver", "gold"]

    def __init__(self, x, y, chest_type="bronze"):
        self.x = x
        self.y = y
        self.chest_type = chest_type
        self.radius = 15
        self.age = 0
        self.bob_offset = 0
        self.collected = False

        # Rewards based on chest type
        self.rewards = self._generate_rewards()

    def _generate_rewards(self):
        """Generate rewards based on chest type."""
        rewards = []

        if self.chest_type == "bronze":
            # 1 reward
            rewards.append(self._random_reward())
        elif self.chest_type == "silver":
            # 2 rewards
            rewards.append(self._random_reward())
            rewards.append(self._random_reward())
        elif self.chest_type == "gold":
            # 3 rewards
            rewards.append(self._random_reward())
            rewards.append(self._random_reward())
            rewards.append(self._random_reward())

        return rewards

    def _random_reward(self):
        """Generate a random reward."""
        reward_types = [
            ("weapon", 30),
            ("passive", 25),
            ("xp", 20),
            ("coins", 15),
            ("evolution", 10),
        ]

        total_weight = sum(w for _, w in reward_types)
        roll = random.uniform(0, total_weight)

        cumulative = 0
        for reward_type, weight in reward_types:
            cumulative += weight
            if roll <= cumulative:
                return reward_type

        return "xp"

    def update(self, dt, player_pos):
        """Update chest state."""
        self.age += dt

        # Bob animation
        self.bob_offset = math.sin(self.age * 3) * 5

        # Check collection
        dx = self.x - player_pos[0]
        dy = self.y - player_pos[1]
        distance = math.sqrt(dx**2 + dy**2)

        if distance < self.radius + 20:  # Pickup range
            self.collected = True

    def draw(self, screen, camera_offset):
        """Draw treasure chest."""
        screen_x = int(self.x) + camera_offset[0]
        screen_y = int(self.y) + camera_offset[1] + self.bob_offset

        # Chest colors based on type
        colors = {
            "bronze": (205, 127, 50),
            "silver": (192, 192, 192),
            "gold": (255, 215, 0),
        }

        chest_color = colors.get(self.chest_type, (255, 215, 0))

        # Glow effect
        glow_radius = self.radius + 10
        glow_surf = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
        glow_color = (*chest_color, 50)
        pygame.draw.circle(glow_surf, glow_color, (glow_radius, glow_radius), glow_radius)
        screen.blit(glow_surf, (screen_x - glow_radius, screen_y - glow_radius))

        # Chest body
        pygame.draw.rect(screen, chest_color,
                        (screen_x - 12, screen_y - 8, 24, 16), border_radius=4)

        # Chest lid
        pygame.draw.rect(screen, chest_color,
                        (screen_x - 12, screen_y - 12, 24, 8), border_radius=4)

        # Lock
        pygame.draw.rect(screen, (255, 255, 0),
                        (screen_x - 3, screen_y - 4, 6, 6))

        # Chest type indicator
        if self.chest_type == "gold":
            # Sparkle effect
            sparkle = int(128 + 127 * math.sin(self.age * 8))
            pygame.draw.circle(screen, (255, 255, 255, sparkle),
                             (screen_x, screen_y - 15), 3)

    def get_rewards_display(self):
        """Get display text for rewards."""
        reward_names = {
            "weapon": "New Weapon",
            "passive": "Passive Item",
            "xp": "Bonus XP",
            "coins": "Gold Coins",
            "evolution": "Weapon Evolution!",
        }
        return [reward_names.get(r, r) for r in self.rewards]


# Import math and pygame
import math
import pygame


class ChestManager:
    """Manages treasure chests."""

    def __init__(self):
        self.chests = []
        self.total_chests_opened = 0

    def spawn_chest(self, x, y, chest_type="bronze"):
        """Spawn a treasure chest."""
        chest = TreasureChest(x, y, chest_type)
        self.chests.append(chest)
        return chest

    def spawn_boss_drop(self, x, y, boss_difficulty=1):
        """Spawn a chest from boss defeat."""
        # Determine chest type based on boss difficulty
        if boss_difficulty >= 3:
            chest_type = "gold"
        elif boss_difficulty >= 2:
            chest_type = "silver"
        else:
            chest_type = "bronze"

        return self.spawn_chest(x, y, chest_type)

    def update(self, dt, player_pos):
        """Update all chests."""
        for chest in self.chests[:]:
            chest.update(dt, player_pos)

            if chest.collected:
                self.chests.remove(chest)
                self.total_chests_opened += 1
                return chest.rewards  # Return rewards for processing

        return []

    def draw(self, screen, camera_offset):
        """Draw all chests."""
        for chest in self.chests:
            chest.draw(screen, camera_offset)
