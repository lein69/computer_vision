"""
Stage Items - Special items that spawn on the map.
Rosary, Vacuum, Clock, Reroll, Skip, Banish.
"""

import math
import random
import pygame


class StageItem:
    """Special item that spawns on the map."""

    ITEM_TYPES = {
        "Rosary": {
            "color": (255, 255, 255),
            "description": "Instantly kills all enemies on screen",
            "effect": "kill_all",
        },
        "Vacuum": {
            "color": (100, 100, 255),
            "description": "Collects all XP orbs on screen",
            "effect": "collect_xp",
        },
        "Clock": {
            "color": (100, 255, 100),
            "description": "Pauses all enemies for 5 seconds",
            "effect": "freeze_enemies",
        },
        "Reroll": {
            "color": (255, 200, 100),
            "description": "Rerolls level-up choices",
            "effect": "reroll_choices",
        },
        "Skip": {
            "color": (200, 200, 200),
            "description": "Skips next level-up",
            "effect": "skip_level",
        },
        "Banish": {
            "color": (150, 100, 255),
            "description": "Banishes an enemy type temporarily",
            "effect": "banish_enemy",
        },
        "Candelabrador": {
            "color": (255, 150, 50),
            "description": "+10% Area",
            "effect": "passive_area",
        },
        "Clover": {
            "color": (100, 255, 100),
            "description": "+10% Luck",
            "effect": "passive_luck",
        },
        "Crown": {
            "color": (255, 215, 0),
            "description": "+8% XP Gain",
            "effect": "passive_growth",
        },
        "Spellbinder": {
            "color": (150, 100, 255),
            "description": "+10% Duration",
            "effect": "passive_duration",
        },
        "Skull": {
            "color": (255, 100, 100),
            "description": "+10% Enemy HP/Speed",
            "effect": "passive_curse",
        },
    }

    def __init__(self, x, y, item_type):
        self.x = x
        self.y = y
        self.item_type = item_type
        self.radius = 12
        self.age = 0
        self.bob_offset = 0
        self.collected = False

        self.info = self.ITEM_TYPES.get(item_type, self.ITEM_TYPES["Candelabrador"])
        self.color = self.info["color"]

    def update(self, dt, player_pos):
        """Update stage item."""
        self.age += dt
        self.bob_offset = math.sin(self.age * 3) * 4

        # Check collection
        dx = self.x - player_pos[0]
        dy = self.y - player_pos[1]
        distance = math.sqrt(dx**2 + dy**2)

        if distance < self.radius + 20:
            self.collected = True

    def draw(self, screen, camera_offset):
        """Draw stage item."""
        screen_x = int(self.x) + camera_offset[0]
        screen_y = int(self.y) + camera_offset[1] + self.bob_offset

        # Glow effect
        glow_radius = self.radius + 8
        glow_surf = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (*self.color, 60), (glow_radius, glow_radius), glow_radius)
        screen.blit(glow_surf, (screen_x - glow_radius, screen_y - glow_radius))

        # Item circle
        pygame.draw.circle(screen, self.color, (screen_x, screen_y), self.radius)
        pygame.draw.circle(screen, (255, 255, 255), (screen_x, screen_y), self.radius, 2)

        # Icon based on type
        self._draw_icon(screen, screen_x, screen_y)

    def _draw_icon(self, screen, x, y):
        """Draw item-specific icon."""
        if self.item_type == "Rosary":
            # Cross
            pygame.draw.rect(screen, (255, 255, 255), (x - 2, y - 8, 4, 16))
            pygame.draw.rect(screen, (255, 255, 255), (x - 6, y - 2, 12, 4))
        elif self.item_type == "Vacuum":
            # Swirl
            for angle in range(0, 360, 60):
                rad = math.radians(angle)
                px = x + math.cos(rad) * 5
                py = y + math.sin(rad) * 5
                pygame.draw.circle(screen, (255, 255, 255), (int(px), int(py)), 2)
        elif self.item_type == "Clock":
            # Clock face
            pygame.draw.circle(screen, (255, 255, 255), (x, y), 6, 1)
            pygame.draw.line(screen, (255, 255, 255), (x, y), (x, y - 5), 2)
            pygame.draw.line(screen, (255, 255, 255), (x, y), (x + 4, y), 2)
        elif self.item_type == "Reroll":
            # Dice
            pygame.draw.rect(screen, (255, 255, 255), (x - 5, y - 5, 10, 10), 1)
            pygame.draw.circle(screen, (255, 255, 255), (x, y), 2)
        elif self.item_type == "Skip":
            # Arrow
            pygame.draw.polygon(screen, (255, 255, 255), [
                (x - 6, y - 6), (x + 6, y), (x - 6, y + 6)
            ])
        elif self.item_type == "Banish":
            # X mark
            pygame.draw.line(screen, (255, 255, 255), (x - 5, y - 5), (x + 5, y + 5), 2)
            pygame.draw.line(screen, (255, 255, 255), (x - 5, y + 5), (x + 5, y - 5), 2)
        elif self.item_type in ["Candelabrador", "Clover", "Crown", "Spellbinder", "Skull"]:
            # Question mark for passives
            font = pygame.font.Font(None, 20)
            text = font.render("?", True, (255, 255, 255))
            rect = text.get_rect(center=(x, y))
            screen.blit(text, rect)


class StageItemManager:
    """Manages stage items."""

    def __init__(self):
        self.items = []
        self.spawn_timer = 0
        self.spawn_interval = 60  # Spawn item every 60 seconds

    def spawn_random_item(self, x, y):
        """Spawn a random stage item."""
        item_types = list(StageItem.ITEM_TYPES.keys())
        item_type = random.choice(item_types)

        item = StageItem(x, y, item_type)
        self.items.append(item)
        return item

    def update(self, dt, player_pos, game_time):
        """
        Update stage items.

        Returns:
            list: Collected items for effect processing
        """
        collected = []

        # Auto-spawn items periodically
        self.spawn_timer += dt
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_timer = 0
            # Spawn off-screen
            angle = random.uniform(0, 2 * math.pi)
            x = player_pos[0] + math.cos(angle) * 400
            y = player_pos[1] + math.sin(angle) * 400
            self.spawn_random_item(x, y)

        # Update existing items
        for item in self.items[:]:
            item.update(dt, player_pos)

            if item.collected:
                self.items.remove(item)
                collected.append(item)

        return collected

    def draw(self, screen, camera_offset):
        """Draw all stage items."""
        for item in self.items:
            item.draw(screen, camera_offset)
