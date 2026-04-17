"""
Ability System - Manages player special abilities with cooldowns.
"""

import pygame
import math


class Ability:
    """Special ability with cooldown."""

    def __init__(self, name, description, gesture, cooldown, effect_fn, color, icon_path=None):
        self.name = name
        self.description = description
        self.gesture = gesture  # e.g., "both_fists", "both_open"
        self.cooldown = cooldown  # seconds
        self.current_cooldown = 0  # current remaining cooldown
        self.effect_fn = effect_fn  # function to call when activated
        self.color = color
        self.icon_path = icon_path
        self.active = False
        self.duration = 0  # how long the ability lasts
        self.active_timer = 0

    def activate(self):
        """Activate the ability."""
        if self.current_cooldown <= 0:
            self.current_cooldown = self.cooldown
            self.active = True
            if self.effect_fn:
                self.effect_fn()
            return True
        return False

    def update(self, dt):
        """Update cooldown and duration timers."""
        if self.current_cooldown > 0:
            self.current_cooldown -= dt
            if self.current_cooldown < 0:
                self.current_cooldown = 0

        if self.active:
            self.active_timer -= dt
            if self.active_timer <= 0:
                self.active = False

    def is_ready(self):
        """Check if ability is ready."""
        return self.current_cooldown <= 0

    def get_cooldown_percent(self):
        """Get cooldown as percentage (0-100)."""
        return (self.current_cooldown / self.cooldown) * 100


class AbilitySystem:
    """Manages all player abilities."""

    def __init__(self, player=None):
        self.player = player
        self.abilities = []
        self.selected_abilities = [None, None, None]  # 3 slots now

        # Define available abilities
        self._define_abilities()

    def _define_abilities(self):
        """Define all available abilities."""
        self.all_abilities = [
            Ability(
                name="Holy Shield",
                description="Reduces 80% damage for 5 seconds",
                gesture="both_fists",
                cooldown=25,
                effect_fn=self._shield_effect,
                color=(255, 215, 0),
            ),
            Ability(
                name="Radiant Burst",
                description="AoE damage around player",
                gesture="both_open",
                cooldown=20,
                effect_fn=self._burst_effect,
                color=(255, 150, 50),
            ),
            Ability(
                name="Domain Expansion",
                description="Unlimited Void - Freeze & damage all enemies",
                gesture="both_point",
                cooldown=60,
                effect_fn=self._domain_effect,
                color=(150, 100, 255),
            ),
            Ability(
                name="Shadow Clone",
                description="Create 3 clones that auto-fire for 15s",
                gesture="fist_and_open",
                cooldown=45,
                effect_fn=self._clone_effect,
                color=(100, 200, 255),
            ),
        ]

    def _shield_effect(self):
        """Holy Shield effect."""
        if self.player:
            self.player.shield_active = True
            self.player.shield_timer = 5.0
            self.player.shield_duration = 5.0

    def _burst_effect(self):
        """Radiant Burst effect."""
        if self.player:
            burst_radius = 150
            burst_damage = 50
            self._pending_burst = {
                'x': self.player.x,
                'y': self.player.y,
                'radius': burst_radius,
                'damage': burst_damage,
                'type': 'burst',
            }

    def _domain_effect(self):
        """Domain Expansion effect."""
        if self.player:
            self._pending_burst = {
                'x': self.player.x,
                'y': self.player.y,
                'radius': 300,
                'damage': 100,
                'type': 'domain',
            }

    def _clone_effect(self):
        """Shadow Clone effect."""
        if self.player:
            self._pending_burst = {
                'x': self.player.x,
                'y': self.player.y,
                'type': 'shadow_clone',
            }

    def select_ability(self, slot_index, ability_index):
        """Select an ability for a slot."""
        if slot_index < len(self.selected_abilities) and ability_index < len(self.all_abilities):
            self.selected_abilities[slot_index] = self.all_abilities[ability_index]

    def update(self, dt):
        """Update all abilities."""
        for ability in self.selected_abilities:
            if ability:
                ability.update(dt)

        # Check if burst needs to be processed
        if hasattr(self, '_pending_burst'):
            burst_info = self._pending_burst
            del self._pending_burst
            return burst_info

        return None

    def activate_by_gesture(self, gesture):
        """Activate ability by gesture name."""
        for ability in self.selected_abilities:
            if ability and ability.gesture == gesture and ability.is_ready():
                return ability.activate()
        return False

    def get_ability_info(self, slot_index):
        """Get ability info for a slot."""
        if slot_index < len(self.selected_abilities):
            ability = self.selected_abilities[slot_index]
            if ability:
                return {
                    'name': ability.name,
                    'cooldown': ability.cooldown,
                    'current_cooldown': ability.current_cooldown,
                    'is_ready': ability.is_ready(),
                    'cooldown_percent': ability.get_cooldown_percent(),
                    'gesture': ability.gesture,
                    'color': ability.color,
                    'description': ability.description,
                }
        return None
