"""
Boss System - Boss that spawns every 3 minutes.
Uses sprite loading with fallback to shape drawing.
"""

import math
import random
import pygame
import os


class Boss:
    """Boss enemy with sprite loading."""

    def __init__(self, x, y, boss_type, difficulty=1, screen_width=1280, screen_height=720):
        self.x = float(x)
        self.y = float(y)
        self.boss_type = boss_type
        self.difficulty = difficulty
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.enemy_type = boss_type  # For compatibility

        # Stats - MADE SIGNIFICANTLY HARDER
        boss_data = {
            "Skeleton King": {"radius": 50, "speed": 80, "health": 800, "damage": 60, "color": (220, 220, 220)},
            "Vampire Lord": {"radius": 45, "speed": 110, "health": 1200, "damage": 75, "color": (150, 0, 150)},
            "Demon": {"radius": 55, "speed": 75, "health": 1800, "damage": 90, "color": (255, 100, 0)},
            "Golem": {"radius": 60, "speed": 50, "health": 3000, "damage": 120, "color": (120, 120, 130)},
            "Reaper": {"radius": 40, "speed": 160, "health": 1500, "damage": 80, "color": (50, 50, 80)},
        }

        data = boss_data.get(boss_type, boss_data["Skeleton King"])
        scale = 1 + (difficulty - 1) * 0.3  # Reduced scaling

        self.radius = int(data["radius"] * scale)
        self.speed = data["speed"] * 1.2  # 20% faster
        self.max_health = int(data["health"] * scale * 1.2)  # 20% more health
        self.health = self.max_health
        self.damage = int(data["damage"] * scale * 1.2)  # 20% more damage
        self.xp_reward = int(100 * scale)
        self.color = data["color"]

        # Load sprite
        self.sprite = self._load_sprite()
        self.sprite_size = self.radius * 2

        # Animation
        self.animation_frame = 0
        self.animation_timer = 0
        self.animation_speed = 0.15
        self.phase = 1
        self.attack_timer = 2.0

        # Death
        self.death_timer = 0
        self.is_dying = False

        # Status effects compatibility
        self.burning = 0
        self.burn_timer = 0
        self.slowed = False
        self.slow_timer = 0
        self.original_speed = self.speed

    def _load_sprite(self):
        """Load boss sprite from file."""
        try:
            # Map boss type to filename
            sprite_map = {
                "Skeleton King": "boss_skeleton_king.png",
                "Vampire Lord": "boss_vampire_lord.png",
                "Demon": "boss_demon.png",
                "Golem": "boss_golem.png",
                "Reaper": "boss_reaper.png",
            }
            filename = sprite_map.get(self.boss_type, "boss_skeleton_king.png")
            sprite_path = os.path.join("sprites", "bosses", filename)
            
            if os.path.exists(sprite_path):
                sprite = pygame.image.load(sprite_path).convert_alpha()
                print(f"Loaded boss sprite: {filename}")
                return sprite
            else:
                print(f"Boss sprite not found: {sprite_path}")
        except Exception as e:
            print(f"Error loading boss sprite: {e}")
        return None

    def update(self, dt, player_pos):
        """Update boss position and animation."""
        try:
            if self.is_dying:
                self.death_timer -= dt
                return

            # Move toward player
            dx = player_pos[0] - self.x
            dy = player_pos[1] - self.y
            distance = math.sqrt(dx ** 2 + dy ** 2)

            if distance > 0:
                dx /= distance
                dy /= distance
                self.x += dx * self.speed * dt
                self.y += dy * self.speed * dt

            # Animation
            self.animation_timer += dt
            if self.animation_timer >= self.animation_speed:
                self.animation_timer = 0
                self.animation_frame = (self.animation_frame + 1) % 4

            # Phase transitions
            if self.max_health > 0:
                health_pct = self.health / self.max_health
                if health_pct < 0.3 and self.phase < 3:
                    self.phase = 3
                elif health_pct < 0.6 and self.phase < 2:
                    self.phase = 2
        except:
            pass

    def take_damage(self, damage):
        """Apply damage to boss."""
        self.health -= damage
        if self.health <= 0:
            self.health = 0
            self.is_dying = True
            self.death_timer = 0.5
            return True
        return False

    def draw(self, screen):
        """Draw boss using sprite or fallback to shapes."""
        try:
            # Note: self.x and self.y are temporarily set to screen coordinates by the renderer
            screen_x = int(self.x)
            screen_y = int(self.y)

            # Death flash
            if self.is_dying:
                if self.death_timer <= 0:
                    return
                flash_color = (255, 255, 255)
            else:
                flash_color = self.color

            # Draw sprite if available and not dying
            if self.sprite and not self.is_dying:
                try:
                    # Get sprite dimensions - sprite might be a sprite sheet with multiple frames
                    sprite_width = self.sprite.get_width()
                    sprite_height = self.sprite.get_height()
                    
                    # Check if sprite is valid
                    if sprite_width == 0 or sprite_height == 0:
                        raise ValueError("Invalid sprite dimensions")
                    
                    # Assume sprite sheet has 4 frames horizontally, take first frame
                    frame_width = max(1, sprite_width // 4)
                    frame_height = sprite_height
                    
                    # Extract first frame - ensure we don't go out of bounds
                    if frame_width > sprite_width:
                        frame_width = sprite_width
                    if frame_height > sprite_height:
                        frame_height = sprite_height
                        
                    first_frame = self.sprite.subsurface((0, 0, frame_width, frame_height))
                    
                    # Scale to match radius
                    target_size = max(20, self.radius * 2)
                    scale_factor = target_size / max(frame_width, frame_height)
                    new_width = max(1, int(frame_width * scale_factor))
                    new_height = max(1, int(frame_height * scale_factor))
                    
                    scaled_sprite = pygame.transform.scale(first_frame, (new_width, new_height))
                    # Center the sprite
                    sprite_rect = scaled_sprite.get_rect(center=(screen_x, screen_y))
                    screen.blit(scaled_sprite, sprite_rect)
                except Exception as e:
                    # Fallback if sprite processing fails
                    print(f"Sprite draw error for {self.boss_type}: {e}")
                    pygame.draw.circle(screen, flash_color, (screen_x, screen_y), self.radius)
                    pygame.draw.circle(screen, (255, 255, 255), (screen_x, screen_y), self.radius, 3)
            else:
                # Fallback: Draw boss body (large circle)
                pygame.draw.circle(screen, flash_color, (screen_x, screen_y), self.radius)
                pygame.draw.circle(screen, (255, 255, 255), (screen_x, screen_y), self.radius, 3)

                # Draw eyes
                eye_size = max(3, self.radius // 8)
                eye_offset = self.radius // 3
                pygame.draw.circle(screen, (255, 0, 0), (screen_x - eye_offset, screen_y - eye_offset // 2), eye_size)
                pygame.draw.circle(screen, (255, 0, 0), (screen_x + eye_offset, screen_y - eye_offset // 2), eye_size)

            # Phase aura (using RGB only, no alpha for pygame.draw.circle)
            if not self.is_dying:
                if self.phase == 2:
                    pygame.draw.circle(screen, (255, 150, 0), (screen_x, screen_y), self.radius + 15, 3)
                elif self.phase == 3:
                    pygame.draw.circle(screen, (255, 0, 0), (screen_x, screen_y), self.radius + 20, 3)

            # Health bar above boss (only if not dying)
            if not self.is_dying:
                bar_width = self.radius * 3
                bar_height = 10
                bar_x = screen_x - bar_width // 2
                bar_y = screen_y - self.radius - 20

                # Background
                pygame.draw.rect(screen, (40, 40, 40), (int(bar_x), int(bar_y), int(bar_width), bar_height), border_radius=5)

                # Fill
                if self.max_health > 0:
                    health_pct = max(0, min(1, self.health / self.max_health))
                    health_width = int(bar_width * health_pct)
                    health_color = (255, 50, 50) if health_pct > 0.3 else (255, 150, 0)
                    pygame.draw.rect(screen, health_color, (int(bar_x), int(bar_y), health_width, bar_height), border_radius=5)

                # Boss name
                font = pygame.font.Font(None, 22)
                name_text = font.render(self.boss_type, True, (255, 215, 0))
                name_rect = name_text.get_rect(center=(screen_x, bar_y - 12))
                screen.blit(name_text, name_rect)

                # Phase text
                if self.phase > 1:
                    phase_text = font.render(f"Phase {self.phase}", True, (255, 100, 100))
                    phase_rect = phase_text.get_rect(center=(screen_x, bar_y - 28))
                    screen.blit(phase_text, phase_rect)
        except Exception as e:
            # Print error for debugging but don't crash
            import traceback
            print(f"Boss draw error: {e}")
            traceback.print_exc()
            pass


class BossSpawner:
    """Manages boss spawning every 3 minutes."""

    def __init__(self, screen_width=1280, screen_height=720, stage_manager=None):
        self.boss_timer = 0
        self.boss_interval = 180  # 3 minutes
        self.boss_count = 0
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.stage_manager = stage_manager
        self.spawned_this_check = False

    def update(self, dt, player_pos, game_time):
        """Check if boss should spawn."""
        try:
            # Reset spawn flag every interval
            if int(game_time) % self.boss_interval == 0 and self.spawned_this_check:
                self.spawned_this_check = False

            # Spawn boss
            if game_time > 0 and game_time >= self.boss_interval:
                next_spawn = (self.boss_count + 1) * self.boss_interval
                if game_time >= next_spawn and not self.spawned_this_check:
                    self.spawned_this_check = True
                    self.boss_count += 1
                    return self._create_boss(player_pos)
        except:
            pass
        return None

    def _create_boss(self, player_pos):
        """Create boss at player position."""
        # Choose boss type
        boss_type = "Skeleton King"
        if self.stage_manager and self.stage_manager.current_stage:
            bosses = self.stage_manager.current_stage.boss_types
            if bosses:
                boss_type = bosses[self.boss_count % len(bosses)]

        # Spawn off-screen
        angle = random.uniform(0, 2 * math.pi)
        dist = max(self.screen_width, self.screen_height) / 2 + 100
        x = player_pos[0] + math.cos(angle) * dist
        y = player_pos[1] + math.sin(angle) * dist

        return Boss(x, y, boss_type, difficulty=1 + self.boss_count * 0.3,
                    screen_width=self.screen_width, screen_height=self.screen_height)

    def get_next_boss_time(self, game_time):
        """Time until next boss."""
        if self.boss_count == 0:
            return max(0, self.boss_interval - game_time)
        next_time = (self.boss_count + 1) * self.boss_interval
        return max(0, next_time - game_time)
