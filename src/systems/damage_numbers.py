"""
Damage Numbers - Floating damage text popup system.
"""

import pygame
import random


class DamageNumber:
    """Floating damage number."""

    def __init__(self, x, y, damage, is_critical=False, is_heal=False):
        self.x = x + random.uniform(-15, 15)
        self.y = y
        self.damage = damage
        self.is_critical = is_critical
        self.is_heal = is_heal
        self.age = 0
        self.lifetime = 1.0  # seconds
        self.rise_speed = 60  # pixels per second
        self.alpha = 255

    def update(self, dt):
        """Update damage number."""
        self.age += dt
        self.y -= self.rise_speed * dt

        # Fade out
        if self.age > self.lifetime * 0.6:
            fade_progress = (self.age - self.lifetime * 0.6) / (self.lifetime * 0.4)
            self.alpha = int(255 * (1 - fade_progress))

        return self.age >= self.lifetime

    def draw(self, screen, camera_offset):
        """Draw damage number."""
        screen_x = int(self.x) + camera_offset[0]
        screen_y = int(self.y) + camera_offset[1]

        # Choose color based on type
        if self.is_heal:
            color = (100, 255, 100)
        elif self.is_critical:
            color = (255, 255, 0)
        else:
            color = (255, 255, 255)

        # Font size based on damage
        if self.is_critical:
            font_size = 28
        else:
            font_size = min(24, 16 + int(self.damage / 10))

        font = pygame.font.Font(None, font_size)

        # Format damage text
        if self.damage >= 1000:
            text = f"{self.damage/1000:.1f}k"
        else:
            text = str(int(self.damage))

        # Add symbols
        if self.is_critical:
            text = f"CRIT {text}!"
        elif self.is_heal:
            text = f"+{text}"

        # Render with outline
        text_surf = font.render(text, True, color)
        text_surf.set_alpha(self.alpha)

        # Shadow
        shadow_surf = font.render(text, True, (0, 0, 0))
        shadow_surf.set_alpha(self.alpha // 2)
        screen.blit(shadow_surf, (screen_x + 1, screen_y + 1))

        # Main text
        screen.blit(text_surf, (screen_x, screen_y))


class DamageNumberManager:
    """Manages all damage numbers."""

    def __init__(self):
        self.numbers = []
        self.max_numbers = 50  # Prevent lag with too many numbers

    def add_damage(self, x, y, damage, is_critical=False):
        """Add a damage number."""
        if len(self.numbers) >= self.max_numbers:
            # Remove oldest if at limit
            self.numbers.pop(0)

        self.numbers.append(DamageNumber(x, y, damage, is_critical))

    def add_heal(self, x, y, amount):
        """Add a heal number."""
        if len(self.numbers) >= self.max_numbers:
            self.numbers.pop(0)

        self.numbers.append(DamageNumber(x, y, amount, is_heal=True))

    def update(self, dt):
        """Update all damage numbers."""
        self.numbers = [n for n in self.numbers if not n.update(dt)]

    def draw(self, screen, camera_offset):
        """Draw all damage numbers."""
        for number in self.numbers:
            number.draw(screen, camera_offset)
