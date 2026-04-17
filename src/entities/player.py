import pygame
import math
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))

from src.systems.build_system import BuildSystem


class Player:
    """
    Player character class for the game.
    Handles movement, health, XP, and level system.
    """

    def __init__(self, x, y, radius=20):
        self.x = x
        self.y = y
        self.radius = radius
        self.speed = 200  # pixels per second
        self.color = (0, 255, 0)  # Green

        # Load pixel art sprites
        self.sprites = self._load_sprites()
        self.animation_frame = 0
        self.animation_timer = 0
        self.animation_speed = 0.15  # seconds per frame
        self.is_moving = False
        self.facing_right = True

        # Stats
        self.max_health = 100
        self.health = 100
        self.xp = 0
        self.xp_to_next_level = 50  # Tăng từ 20 lên 50 để ít level-up hơn
        self.level = 1
        self.weapon_slots = []

        # Build system
        self.build_system = BuildSystem()

        # Shield
        self.shield_active = False
        self.shield_duration = 3.0
        self.shield_cooldown = 10.0
        self.shield_timer = 0
        self.shield_cooldown_timer = 0

        # Invincibility frames
        self.invincible = False
        self.invincible_timer = 0

        # Health regen
        self.health_regen = 0

    def _load_sprites(self):
        """Load player sprite sheet."""
        sprites = {}
        try:
            sprite_path = os.path.join("sprites", "player.png")
            if os.path.exists(sprite_path):
                sheet = pygame.image.load(sprite_path).convert_alpha()
                # Sheet has 4 frames, each 32x48
                frame_width = 32
                frame_height = 48
                sprites['sheet'] = sheet
                sprites['frame_width'] = frame_width
                sprites['frame_height'] = frame_height
                sprites['num_frames'] = 4
            else:
                sprites = None
        except Exception:
            sprites = None
        return sprites
        
    def update(self, dt, movement_vector):
        """Update player state."""
        # Update build system
        aura_result = self.build_system.update(dt, (self.x, self.y), movement_vector)

        # Track movement for animation
        self.is_moving = movement_vector != (0, 0)
        
        # Update facing direction
        if movement_vector[0] > 0:
            self.facing_right = True
        elif movement_vector[0] < 0:
            self.facing_right = False

        # Update animation
        if self.is_moving:
            self.animation_timer += dt
            if self.animation_timer >= self.animation_speed:
                self.animation_timer = 0
                self.animation_frame = (self.animation_frame + 1) % 4
        else:
            # Reset to idle frame when not moving
            self.animation_frame = 0
            self.animation_timer = 0

        # Handle movement
        if movement_vector != (0, 0):
            self.x += movement_vector[0] * self.speed * dt
            self.y += movement_vector[1] * self.speed * dt

        # Update shield timers
        if self.shield_active:
            self.shield_timer -= dt
            if self.shield_timer <= 0:
                self.shield_active = False
                self.shield_cooldown_timer = self.shield_cooldown

        if self.shield_cooldown_timer > 0:
            self.shield_cooldown_timer -= dt

        if self.invincible:
            self.invincible_timer -= dt
            if self.invincible_timer <= 0:
                self.invincible = False

        return aura_result
    
    # ============ Proxy properties for build system ============
    @property
    def build(self):
        return self.build_system.build
    
    @build.setter
    def build(self, value):
        self.build_system.build = value
    
    @property
    def build_level(self):
        return self.build_system.build_level
    
    @property
    def build_xp(self):
        return self.build_system.build_xp
    
    @property
    def build_xp_to_next(self):
        return self.build_system.build_xp_to_next
    
    @property
    def build_tendency(self):
        return self.build_system.build_tendency
    
    @property
    def damage_multiplier(self):
        return self.build_system.damage_multiplier
    
    @damage_multiplier.setter
    def damage_multiplier(self, value):
        self.build_system.damage_multiplier = value
    
    @property
    def attack_speed_multiplier(self):
        return self.build_system.attack_speed_multiplier
    
    @attack_speed_multiplier.setter
    def attack_speed_multiplier(self, value):
        self.build_system.attack_speed_multiplier = value
    
    @property
    def critical_chance(self):
        return self.build_system.critical_chance
    
    @critical_chance.setter
    def critical_chance(self, value):
        self.build_system.critical_chance = value
    
    @property
    def critical_damage(self):
        return self.build_system.critical_damage
    
    @critical_damage.setter
    def critical_damage(self, value):
        self.build_system.critical_damage = value
    
    @property
    def projectile_count_bonus(self):
        return self.build_system.projectile_count_bonus
    
    @projectile_count_bonus.setter
    def projectile_count_bonus(self, value):
        self.build_system.projectile_count_bonus = value
    
    @property
    def bounce_count(self):
        return self.build_system.bounce_count
    
    @bounce_count.setter
    def bounce_count(self, value):
        self.build_system.bounce_count = value
    
    @property
    def explosion_radius(self):
        return self.build_system.explosion_radius
    
    @explosion_radius.setter
    def explosion_radius(self, value):
        self.build_system.explosion_radius = value
    
    @property
    def combo_kills(self):
        return self.build_system.combo_kills
    
    @combo_kills.setter
    def combo_kills(self, value):
        self.build_system.combo_kills = value
    
    @property
    def combo_damage_bonus(self):
        return self.build_system.combo_damage_bonus
    
    @combo_damage_bonus.setter
    def combo_damage_bonus(self, value):
        self.build_system.combo_damage_bonus = value
    
    @property
    def combo_timer(self):
        return self.build_system.combo_timer
    
    @combo_timer.setter
    def combo_timer(self, value):
        self.build_system.combo_timer = value
    
    @property
    def damage_reduction(self):
        return self.build_system.damage_reduction
    
    @damage_reduction.setter
    def damage_reduction(self, value):
        self.build_system.damage_reduction = value
    
    @property
    def aura_radius(self):
        return self.build_system.aura_radius
    
    @aura_radius.setter
    def aura_radius(self, value):
        self.build_system.aura_radius = value
    
    @property
    def aura_damage(self):
        return self.build_system.aura_damage
    
    @aura_damage.setter
    def aura_damage(self, value):
        self.build_system.aura_damage = value
    
    @property
    def aura_timer(self):
        return self.build_system.aura_timer
    
    @aura_timer.setter
    def aura_timer(self, value):
        self.build_system.aura_timer = value
    
    @property
    def shield_regen(self):
        return self.build_system.shield_regen
    
    @shield_regen.setter
    def shield_regen(self, value):
        self.build_system.shield_regen = value
    
    @property
    def shield_regen_timer(self):
        return self.build_system.shield_regen_timer
    
    @shield_regen_timer.setter
    def shield_regen_timer(self, value):
        self.build_system.shield_regen_timer = value
    
    @property
    def standing_still_bonus(self):
        return self.build_system.standing_still_bonus
    
    @standing_still_bonus.setter
    def standing_still_bonus(self, value):
        self.build_system.standing_still_bonus = value
    
    @property
    def standing_still_timer(self):
        return self.build_system.standing_still_timer
    
    @standing_still_timer.setter
    def standing_still_timer(self, value):
        self.build_system.standing_still_timer = value
    
    @property
    def shockwave_on_hit(self):
        return self.build_system.shockwave_on_hit
    
    @shockwave_on_hit.setter
    def shockwave_on_hit(self, value):
        self.build_system.shockwave_on_hit = value
    
    @property
    def shockwave_radius(self):
        return self.build_system.shockwave_radius
    
    @shockwave_radius.setter
    def shockwave_radius(self, value):
        self.build_system.shockwave_radius = value
    
    @property
    def shockwave_damage(self):
        return self.build_system.shockwave_damage
    
    @shockwave_damage.setter
    def shockwave_damage(self, value):
        self.build_system.shockwave_damage = value
    
    # Special projectile properties
    @property
    def dual_shot(self):
        return self.build_system.dual_shot
    
    @dual_shot.setter
    def dual_shot(self, value):
        self.build_system.dual_shot = value
    
    @property
    def triple_shot(self):
        return self.build_system.triple_shot
    
    @triple_shot.setter
    def triple_shot(self, value):
        self.build_system.triple_shot = value
    
    @property
    def piercing(self):
        return self.build_system.piercing
    
    @piercing.setter
    def piercing(self, value):
        self.build_system.piercing = value
    
    @property
    def fire_bullets(self):
        return self.build_system.fire_bullets
    
    @fire_bullets.setter
    def fire_bullets(self, value):
        self.build_system.fire_bullets = value
    
    @property
    def fire_damage(self):
        return self.build_system.fire_damage
    
    @fire_damage.setter
    def fire_damage(self, value):
        self.build_system.fire_damage = value
    
    @property
    def ice_bullets(self):
        return self.build_system.ice_bullets
    
    @ice_bullets.setter
    def ice_bullets(self, value):
        self.build_system.ice_bullets = value
    
    @property
    def slow_amount(self):
        return self.build_system.slow_amount
    
    @slow_amount.setter
    def slow_amount(self, value):
        self.build_system.slow_amount = value
    
    @property
    def slow_duration(self):
        return self.build_system.slow_duration
    
    @slow_duration.setter
    def slow_duration(self, value):
        self.build_system.slow_duration = value
    
    @property
    def lightning_bullets(self):
        return self.build_system.lightning_bullets
    
    @lightning_bullets.setter
    def lightning_bullets(self, value):
        self.build_system.lightning_bullets = value
    
    @property
    def chain_count(self):
        return self.build_system.chain_count
    
    @chain_count.setter
    def chain_count(self, value):
        self.build_system.chain_count = value
    
    @property
    def chain_range(self):
        return self.build_system.chain_range
    
    @chain_range.setter
    def chain_range(self, value):
        self.build_system.chain_range = value
    
    @property
    def split_shot(self):
        return self.build_system.split_shot
    
    @split_shot.setter
    def split_shot(self, value):
        self.build_system.split_shot = value
                
    def take_damage(self, damage):
        """
        Apply damage to player.
        
        Args:
            damage: Amount of damage to take
            
        Returns:
            bool: True if player died, False otherwise
        """
        if not self.invincible and not self.shield_active:
            self.health -= damage
            self.invincible = True
            self.invincible_timer = 0.5  # brief invincibility
            
            if self.health <= 0:
                self.health = 0
                return True
        return False
    
    def gain_xp(self, amount):
        """
        Gain XP and potentially level up.
        
        Args:
            amount: XP amount to gain
            
        Returns:
            bool: True if leveled up, False otherwise
        """
        self.xp += amount
        
        if self.xp >= self.xp_to_next_level:
            self.level_up()
            return True
        return False
    
    def level_up(self):
        """Level up the player."""
        self.level += 1
        self.xp -= self.xp_to_next_level
        self.xp_to_next_level = int(self.xp_to_next_level * 1.5)
        self.max_health += 10
        self.health = self.max_health  # Full heal on level up
        
    def activate_shield(self):
        """Activate shield if cooldown is ready."""
        if self.shield_cooldown_timer <= 0 and not self.shield_active:
            self.shield_active = True
            self.shield_timer = self.shield_duration
            
    def apply_aura_damage(self):
        """Apply aura damage to nearby enemies (Tank build)."""
        if self.aura_radius <= 0:
            return []
        return 'aura_damage'
    
    def take_damage_with_shockwave(self, damage):
        """Take damage and create shockwave if Tank build has it."""
        died = self.take_damage(damage)
        if self.shockwave_on_hit and not died:
            return 'shockwave'
        return None if not died else 'died'
    
    def add_build_tendency(self, buff_build_type, amount=1):
        """Add tendency points to a build direction."""
        self.build_system.add_build_tendency(buff_build_type, amount)
    
    def add_build_xp(self, amount):
        """Add XP towards build level."""
        return self.build_system.add_build_xp(amount)
    
    def add_combo_kill(self):
        """Register a combo kill (DPS build)."""
        self.build_system.add_combo_kill()
            
    def draw(self, screen):
        """Draw player on screen using pixel art sprites."""
        # Draw shield if active
        if self.shield_active:
            shield_radius = self.radius + 15
            shield_color = (100, 150, 255) if self.build != 'tank' else (255, 200, 50)
            pygame.draw.circle(screen, shield_color, (int(self.x), int(self.y)),
                             shield_radius, 3)
            for i in range(3):
                alpha_radius = shield_radius + i * 5
                pygame.draw.circle(screen, shield_color,
                                 (int(self.x), int(self.y)), alpha_radius, 1)

        # Draw player sprite or fallback to shapes
        if self.sprites and 'sheet' in self.sprites:
            self._draw_sprite(screen)
        else:
            self._draw_shape_fallback(screen)
    
    def _draw_sprite(self, screen):
        """Draw player using pixel art sprite sheet."""
        sheet = self.sprites['sheet']
        frame_width = self.sprites['frame_width']
        frame_height = self.sprites['frame_height']
        
        # Get current frame from sheet
        frame_rect = pygame.Rect(
            self.animation_frame * frame_width, 0,
            frame_width, frame_height
        )
        frame_surface = pygame.Surface((frame_width, frame_height), pygame.SRCALPHA)
        frame_surface.blit(sheet, (0, 0), frame_rect)
        
        # Flip if facing left
        if not self.facing_right:
            frame_surface = pygame.transform.flip(frame_surface, True, False)
        
        # Apply invincibility flashing
        if self.invincible:
            if int(pygame.time.get_ticks() / 100) % 2 == 0:
                # White flash
                white_surf = pygame.Surface((frame_width, frame_height), pygame.SRCALPHA)
                white_surf.fill((255, 255, 255, 180))
                frame_surface.blit(white_surf, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)
        
        # Scale sprite to match player size (2x scale for pixel art look)
        scale = 2
        new_width = frame_width * scale
        new_height = frame_height * scale
        frame_surface = pygame.transform.scale(frame_surface, (new_width, new_height))
        
        # Center sprite on player position
        draw_x = int(self.x) - new_width // 2
        draw_y = int(self.y) - new_height // 2
        
        screen.blit(frame_surface, (draw_x, draw_y))
    
    def _draw_shape_fallback(self, screen):
        """Fallback drawing if sprites not loaded (pixel art style)."""
        # Determine player color based on build
        if self.build == 'dps':
            player_color = (255, 100, 50)
            inner_color = (255, 200, 100)
        elif self.build == 'tank':
            player_color = (100, 150, 255)
            inner_color = (150, 200, 255)
        else:
            player_color = self.color
            inner_color = (0, 200, 0)

        # Draw pixelated character
        pixel_size = 4
        
        # Head
        head_y = int(self.y) - self.radius + 4
        for px in range(-3, 4):
            for py in range(-2, 3):
                pygame.draw.rect(screen, (255, 220, 180),
                               (int(self.x) + px * pixel_size, head_y + py * pixel_size,
                                pixel_size, pixel_size))
        
        # Body
        body_y = int(self.y) - 4
        for px in range(-3, 4):
            for py in range(-2, 4):
                pygame.draw.rect(screen, player_color,
                               (int(self.x) + px * pixel_size, body_y + py * pixel_size,
                                pixel_size, pixel_size))
        
        # Inner detail
        pygame.draw.rect(screen, inner_color,
                       (int(self.x) - pixel_size, int(self.y), pixel_size * 2, pixel_size * 2))
        
        # Draw combo indicator for DPS build
        if self.build == 'dps' and self.combo_kills > 0:
            combo_text = pygame.font.Font(None, 20).render(f"{self.combo_kills}x", True, (255, 255, 0))
            screen.blit(combo_text, (int(self.x) + 20, int(self.y) - 10))
        
    def draw_ui(self, screen, screen_width):
        """Draw player UI (health bar, XP bar, level, build info)."""
        bar_width = 250
        bar_height = 24
        start_y = 20  # Starting Y position for UI

        # Build indicator
        if self.build:
            build_name = "DPS" if self.build == 'dps' else "TANK"
            build_color = (255, 100, 50) if self.build == 'dps' else (100, 150, 255)
            build_font = pygame.font.Font(None, 28)
            build_text = build_font.render(f"Build: {build_name} (Lv.{self.build_level})", True, build_color)
            screen.blit(build_text, (20, start_y))

            # Build XP bar
            build_bar_y = start_y + 28
            pygame.draw.rect(screen, (50, 50, 50), (20, build_bar_y, 150, 10), border_radius=5)
            build_xp_width = int((self.build_xp / self.build_xp_to_next) * 150)
            pygame.draw.rect(screen, build_color, (20, build_bar_y, build_xp_width, 10), border_radius=5)
        else:
            # Show build tendency progress
            dps_score = self.build_tendency['dps']
            tank_score = self.build_tendency['tank']
            total = max(1, dps_score + tank_score)

            tendency_font = pygame.font.Font(None, 26)
            tendency_text = tendency_font.render("Build Tendency:", True, (200, 200, 200))
            screen.blit(tendency_text, (20, start_y))

            # Tendency bar
            tend_bar_y = start_y + 25
            tend_bar_width = 200
            pygame.draw.rect(screen, (50, 50, 50), (20, tend_bar_y, tend_bar_width, 12), border_radius=6)

            dps_width = int((dps_score / total) * tend_bar_width)
            if dps_width > 0:
                pygame.draw.rect(screen, (255, 100, 50), (20, tend_bar_y, dps_width, 12), border_radius=6)

            tank_width = int((tank_score / total) * tend_bar_width)
            if tank_width > 0:
                pygame.draw.rect(screen, (100, 150, 255), (20 + tend_bar_width - tank_width, tend_bar_y, tank_width, 12), border_radius=6)

            score_text = pygame.font.Font(None, 22).render(
                f"DPS:{dps_score}  |  TANK:{tank_score}", True, (220, 220, 220))
            screen.blit(score_text, (20, tend_bar_y + 16))

        # Health bar - always below tendency or build info
        health_bar_y = start_y + 70
        pygame.draw.rect(screen, (50, 50, 50), (20, health_bar_y, bar_width, bar_height), border_radius=5)

        health_width = int((self.health / self.max_health) * bar_width)
        health_color = (255, 50, 50) if self.health > self.max_health * 0.3 else (255, 100, 0)
        pygame.draw.rect(screen, health_color, (20, health_bar_y, health_width, bar_height), border_radius=5)
        pygame.draw.rect(screen, (200, 200, 200), (20, health_bar_y, bar_width, bar_height), 2, border_radius=5)

        # Health text
        font = pygame.font.Font(None, 36)
        health_text = font.render(f"HP: {int(self.health)}/{self.max_health}", True, (255, 255, 255))
        screen.blit(health_text, (bar_width + 30, health_bar_y - 2))

        # Health regen indicator (move to right side)
        if self.health_regen > 0:
            regen_text = pygame.font.Font(None, 22).render(f"+{self.health_regen}/s", True, (100, 255, 100))
            screen.blit(regen_text, (bar_width + 30, health_bar_y + 25))

        # XP bar
        xp_bar_y = health_bar_y + bar_height + 8
        pygame.draw.rect(screen, (50, 50, 50), (20, xp_bar_y, bar_width, bar_height - 4), border_radius=5)
        xp_width = int((self.xp / self.xp_to_next_level) * bar_width)
        pygame.draw.rect(screen, (255, 215, 0), (20, xp_bar_y, xp_width, bar_height - 4), border_radius=5)
        pygame.draw.rect(screen, (200, 200, 200), (20, xp_bar_y, bar_width, bar_height - 4), 2, border_radius=5)

        xp_text = pygame.font.Font(None, 20).render(f"XP: {self.xp}/{self.xp_to_next_level}", True, (0, 0, 0))
        screen.blit(xp_text, (25, xp_bar_y + 2))

        # Level text
        level_text = font.render(f"Level: {self.level}", True, (255, 255, 100))
        screen.blit(level_text, (20, xp_bar_y + 28))

        # Damage reduction indicator (Tank)
        if self.build == 'tank' and self.damage_reduction > 0:
            dr_text = pygame.font.Font(None, 22).render(
                f"DR: {int(self.damage_reduction * 100)}%", True, (100, 200, 255))
            screen.blit(dr_text, (bar_width + 30, health_bar_y + 50))

        # Combo indicator (DPS) - move to separate line with more spacing
        if self.build == 'dps' and self.combo_kills > 0:
            combo_y = health_bar_y + 50 if self.build == 'tank' else health_bar_y + 28
            combo_text = pygame.font.Font(None, 24).render(
                f"Combo: {self.combo_kills}x (+{int(self.combo_damage_bonus * 100)}%)",
                True, (255, 200, 50))
            screen.blit(combo_text, (bar_width + 30, combo_y))
