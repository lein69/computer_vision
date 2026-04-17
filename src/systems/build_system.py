"""
Build System - Handles player build tendency and progression.
Player's build forms naturally based on buff choices.
"""

import pygame


class BuildSystem:
    """
    Manages player build tendency and automatic build determination.
    Build is determined by which direction player leans towards (DPS or Tank).
    """
    
    def __init__(self):
        # Build tendency scores
        self.build_tendency = {'dps': 0, 'tank': 0}
        self.build = None  # 'dps' or 'tank', set automatically
        self.build_level = 0
        self.build_xp = 0
        self.build_xp_to_next = 8
        
        # DPS Build Stats
        self.damage_multiplier = 1.0
        self.attack_speed_multiplier = 1.0
        self.critical_chance = 0.05
        self.critical_damage = 2.0
        self.projectile_count_bonus = 0
        self.bounce_count = 0
        self.explosion_radius = 0
        self.combo_kills = 0
        self.combo_damage_bonus = 0
        self.combo_timer = 0
        
        # Special projectile types
        self.dual_shot = False  # Shoot 2 projectiles
        self.triple_shot = False  # Shoot 3 projectiles
        self.piercing = False  # Bullets go through enemies
        self.fire_bullets = False  # Fire damage over time
        self.fire_damage = 0  # Fire DOT damage per second
        self.ice_bullets = False  # Slow enemies
        self.slow_amount = 0.5  # Slow by 50%
        self.slow_duration = 2.0  # Slow lasts 2 seconds
        self.lightning_bullets = False  # Chain lightning
        self.chain_count = 2  # Chain to 2 additional enemies
        self.chain_range = 100  # Chain range
        self.split_shot = False  # Bullets split into 3 on hit
        
        # Tank Build Stats
        self.damage_reduction = 0.0
        self.aura_radius = 0
        self.aura_damage = 0
        self.aura_timer = 0
        self.shield_regen = 0
        self.shield_regen_timer = 0
        self.standing_still_bonus = 0
        self.standing_still_timer = 0
        self.last_position = (0, 0)
        self.shockwave_on_hit = False
        self.shockwave_radius = 60
        self.shockwave_damage = 20
        self.low_hp_shield = False
        self.low_hp_threshold = 0.3
    
    def add_build_tendency(self, buff_build_type, amount=1):
        """
        Add tendency points to a build direction.
        Automatically determines build when difference reaches threshold.
        """
        if buff_build_type in self.build_tendency:
            self.build_tendency[buff_build_type] += amount
            
            # Auto-determine build when difference >= 3
            if self.build is None:
                dps_score = self.build_tendency['dps']
                tank_score = self.build_tendency['tank']
                
                if dps_score - tank_score >= 3:
                    self._set_build('dps')
                elif tank_score - dps_score >= 3:
                    self._set_build('tank')
    
    def _set_build(self, build_type):
        """Set build and apply initial bonuses."""
        self.build = build_type
        
        if build_type == 'dps':
            self.damage_multiplier = 1.2
            self.critical_chance = 0.10
        elif build_type == 'tank':
            self.damage_reduction = 0.15
    
    def add_build_xp(self, amount):
        """
        Add XP towards build level.
        Returns True if build leveled up.
        """
        if self.build is None:
            return False
            
        self.build_xp += amount
        
        if self.build_xp >= self.build_xp_to_next:
            self.build_xp -= self.build_xp_to_next
            self.build_level += 1
            self.build_xp_to_next = int(self.build_xp_to_next * 1.5)
            return True
        return False
    
    def update(self, dt, position, movement_vector):
        """
        Update build system timers and mechanics.
        
        Args:
            dt: Delta time in seconds
            position: (x, y) current player position
            movement_vector: (dx, dy) movement input
            
        Returns:
            str or None: 'aura_damage' if aura should deal damage
        """
        # Track position for standing still detection
        self.last_position = position
        
        # Update standing still timer
        if movement_vector != (0, 0):
            self.standing_still_timer = 0
        else:
            self.standing_still_timer += dt
        
        # DPS: Combo timer decay
        if self.combo_timer > 0:
            self.combo_timer -= dt
            if self.combo_timer <= 0:
                self.combo_kills = 0
                self.combo_damage_bonus = 0
        
        # Tank: Aura damage
        if self.aura_radius > 0 and self.aura_damage > 0:
            self.aura_timer -= dt
            if self.aura_timer <= 0:
                self.aura_timer = 1.0
                return 'aura_damage'
        
        # Tank: Shield regen
        if self.shield_regen > 0:
            self.shield_regen_timer -= dt
            if self.shield_regen_timer <= 0:
                self.shield_regen_timer = 1.0
        
        return None
    
    def add_combo_kill(self):
        """Register a combo kill (DPS build)."""
        if self.build == 'dps':
            self.combo_kills += 1
            self.combo_damage_bonus = min(2.0, self.combo_kills * 0.1)
            self.combo_timer = 5.0  # 5 seconds to maintain combo
    
    def reset(self):
        """Reset build system to initial state."""
        self.build_tendency = {'dps': 0, 'tank': 0}
        self.build = None
        self.build_level = 0
        self.build_xp = 0
        self.build_xp_to_next = 8
        
        # Reset DPS stats
        self.damage_multiplier = 1.0
        self.attack_speed_multiplier = 1.0
        self.critical_chance = 0.05
        self.critical_damage = 2.0
        self.projectile_count_bonus = 0
        self.bounce_count = 0
        self.explosion_radius = 0
        self.combo_kills = 0
        self.combo_damage_bonus = 0
        self.combo_timer = 0
        
        # Reset special projectile types
        self.dual_shot = False
        self.triple_shot = False
        self.piercing = False
        self.fire_bullets = False
        self.fire_damage = 0
        self.ice_bullets = False
        self.slow_amount = 0.5
        self.slow_duration = 2.0
        self.lightning_bullets = False
        self.chain_count = 2
        self.chain_range = 100
        self.split_shot = False
        
        # Reset Tank stats
        self.damage_reduction = 0.0
        self.aura_radius = 0
        self.aura_damage = 0
        self.aura_timer = 0
        self.shield_regen = 0
        self.shield_regen_timer = 0
        self.standing_still_bonus = 0
        self.standing_still_timer = 0
        self.last_position = (0, 0)
        self.shockwave_on_hit = False
        self.shockwave_radius = 60
        self.shockwave_damage = 20
        self.low_hp_shield = False
        self.low_hp_threshold = 0.3
