import pygame
import math
import random
import os


class Enemy:
    """
    Base enemy class for the game.
    """

    def __init__(self, x, y, radius, speed, health, damage, xp_reward, color, sprite_name=None, stage_folder=None):
        self.x = x
        self.y = y
        self.radius = radius
        self.speed = speed
        self.health = health
        self.max_health = health
        self.damage = damage
        self.xp_reward = xp_reward
        self.color = color

        # Sprite animation
        self.sprite_name = sprite_name
        self.stage_folder = stage_folder  # e.g., "stage_1", "stage_2"
        self.sprites = self._load_sprites() if sprite_name else None
        self.animation_frame = 0
        self.animation_timer = 0
        self.animation_speed = 0.2

    def _load_sprites(self):
        """Load enemy sprite sheet from stage-specific folder."""
        sprites = {}
        try:
            # Try stage-specific folder first
            if self.stage_folder:
                sprite_path = os.path.join("sprites", self.stage_folder, f"{self.sprite_name}.png")
            else:
                sprite_path = os.path.join("sprites", f"{self.sprite_name}.png")

            if os.path.exists(sprite_path):
                sheet = pygame.image.load(sprite_path).convert_alpha()
                sprites['sheet'] = sheet
            else:
                # Fallback to root sprites folder
                fallback_path = os.path.join("sprites", f"{self.sprite_name}.png")
                if os.path.exists(fallback_path):
                    sheet = pygame.image.load(fallback_path).convert_alpha()
                    sprites['sheet'] = sheet
                else:
                    sprites = None
        except Exception:
            sprites = None
        return sprites
        
    def update(self, dt, player_pos):
        """
        Move enemy towards player.

        Args:
            dt: Delta time in seconds
            player_pos: (x, y) tuple of player position
        """
        # Calculate direction to player
        dx = player_pos[0] - self.x
        dy = player_pos[1] - self.y
        distance = math.sqrt(dx**2 + dy**2)

        if distance > 0:
            dx /= distance
            dy /= distance
            self.x += dx * self.speed * dt
            self.y += dy * self.speed * dt
        
        # Update animation
        self.animation_timer += dt
        if self.animation_timer >= self.animation_speed:
            self.animation_timer = 0
            if self.sprites and 'sheet' in self.sprites:
                # Count frames in sprite sheet (assume 32px width per frame)
                frame_width = 32
                total_width = self.sprites['sheet'].get_width()
                num_frames = total_width // frame_width
                self.animation_frame = (self.animation_frame + 1) % num_frames
            else:
                self.animation_frame = (self.animation_frame + 1) % 4
            
    def take_damage(self, damage):
        """
        Apply damage to enemy.
        
        Args:
            damage: Amount of damage to take
            
        Returns:
            bool: True if enemy died, False otherwise
        """
        self.health -= damage
        if self.health <= 0:
            return True
        return False
    
    def draw(self, screen):
        """Draw enemy on screen using pixel art sprites."""
        # Draw enemy using sprites or fallback to shapes
        if self.sprites and 'sheet' in self.sprites:
            self._draw_sprite(screen)
        else:
            self._draw_shape_fallback(screen)

        # Draw health bar above enemy
        # Show health bar for all enemies
        is_boss = hasattr(self, 'boss_type')

        # Always show health bar
        if True:  # Show for all enemies
            # Health bar width
            bar_width = self.radius * 1.8 if is_boss else self.radius * 1.5
            bar_height = 4
            bar_x = self.x - bar_width / 2
            bar_y = self.y - self.radius - 8

            # Background
            pygame.draw.rect(screen, (60, 60, 60),
                           (int(bar_x), int(bar_y), int(bar_width), bar_height))

            # Fill
            health_percent = max(0, min(1, self.health / self.max_health))
            health_width = int(health_percent * bar_width)
            health_color = (255, 50, 50) if health_percent > 0.3 else (255, 150, 0)
            pygame.draw.rect(screen, health_color,
                           (int(bar_x), int(bar_y), health_width, bar_height))
    
    def _draw_sprite(self, screen):
        """Draw enemy using sprite sheet."""
        sheet = self.sprites['sheet']

        # All stage sprites use scale 2 for better visibility
        frame_width = sheet.get_width() // 4  # 4 frames
        frame_height = sheet.get_height()
        scale = 2  # Scale up to match player size

        # Get total frames
        total_width = sheet.get_width()
        total_height = sheet.get_height()
        num_frames_x = total_width // frame_width
        num_frames_y = total_height // frame_height
        total_frames = num_frames_x * num_frames_y

        # Clamp animation_frame to valid range to prevent flashing
        self.animation_frame = self.animation_frame % total_frames

        # Get current frame
        frame_x = self.animation_frame % num_frames_x
        frame_y = self.animation_frame // num_frames_x

        frame_rect = pygame.Rect(
            frame_x * frame_width, frame_y * frame_height,
            frame_width, frame_height
        )

        frame_surface = pygame.Surface((frame_width, frame_height), pygame.SRCALPHA)
        frame_surface.blit(sheet, (0, 0), frame_rect)

        # Scale for pixel art look
        new_width = frame_width * scale
        new_height = frame_height * scale
        frame_surface = pygame.transform.scale(frame_surface, (new_width, new_height))

        # Center on enemy position
        draw_x = int(self.x) - new_width // 2
        draw_y = int(self.y) - new_height // 2

        screen.blit(frame_surface, (draw_x, draw_y))

    def _draw_shape_fallback(self, screen):
        """Fallback drawing if sprites not loaded (pixel art style)."""
        # Draw pixelated circle for enemy
        pixel_size = 3
        center_x = int(self.x)
        center_y = int(self.y)
        radius_pixels = max(2, self.radius // pixel_size)
        
        # Draw filled circle using pixels
        for px in range(-radius_pixels, radius_pixels + 1):
            for py in range(-radius_pixels, radius_pixels + 1):
                if px*px + py*py <= radius_pixels*radius_pixels:
                    pygame.draw.rect(screen, self.color,
                                   (center_x + px * pixel_size,
                                    center_y + py * pixel_size,
                                    pixel_size, pixel_size))


class BasicEnemy(Enemy):
    """Vampire - Basic undead foe."""

    def __init__(self, x, y, stage_folder=None):
        super().__init__(x, y, radius=15, speed=80, health=15,
                        damage=10, xp_reward=2, color=(255, 0, 0),
                        sprite_name='enemy_vampire_basic', stage_folder=stage_folder)
        self.enemy_type = "Vampire"


class FastEnemy(Enemy):
    """Vampire Bat - Fast flying minion."""

    def __init__(self, x, y, stage_folder=None):
        super().__init__(x, y, radius=12, speed=150, health=8,
                        damage=5, xp_reward=2, color=(255, 165, 0),
                        sprite_name='enemy_vampire_bat', stage_folder=stage_folder)
        self.enemy_type = "Vampire Bat"


class TankEnemy(Enemy):
    """Vampire Lord - Ancient powerful vampire."""

    def __init__(self, x, y, stage_folder=None):
        super().__init__(x, y, radius=25, speed=50, health=40,
                        damage=20, xp_reward=2, color=(128, 0, 128),
                        sprite_name='enemy_vampire_lord', stage_folder=stage_folder)
        self.enemy_type = "Vampire Lord"


class SwarmingEnemy(Enemy):
    """Vampire Thrall - Weak undead servant."""

    def __init__(self, x, y, stage_folder=None):
        super().__init__(x, y, radius=8, speed=100, health=3,
                        damage=3, xp_reward=2, color=(255, 255, 0),
                        sprite_name='enemy_vampire_swarm', stage_folder=stage_folder)
        self.enemy_type = "Vampire Thrall"


# ===== NEW ENEMY TYPES =====

class SkeletonEnemy(Enemy):
    """Skeleton Warrior - Undead fighter."""

    def __init__(self, x, y, stage_folder=None):
        super().__init__(x, y, radius=14, speed=90, health=18,
                        damage=12, xp_reward=3, color=(220, 220, 200),
                        sprite_name='enemy_skeleton', stage_folder=stage_folder)
        self.enemy_type = "Skeleton"


class ZombieEnemy(Enemy):
    """Zombie - Slow but tough undead."""

    def __init__(self, x, y, stage_folder=None):
        super().__init__(x, y, radius=18, speed=40, health=35,
                        damage=15, xp_reward=4, color=(80, 120, 60),
                        sprite_name='enemy_zombie', stage_folder=stage_folder)
        self.enemy_type = "Zombie"


class GhostEnemy(Enemy):
    """Ghost - Phases through obstacles."""

    def __init__(self, x, y, stage_folder=None):
        super().__init__(x, y, radius=13, speed=120, health=12,
                        damage=8, xp_reward=3, color=(200, 200, 255),
                        sprite_name='enemy_ghost', stage_folder=stage_folder)
        self.enemy_type = "Ghost"
        self.phase_timer = 0


class WerewolfEnemy(Enemy):
    """Werewolf - Fast and aggressive."""

    def __init__(self, x, y, stage_folder=None):
        super().__init__(x, y, radius=16, speed=130, health=22,
                        damage=18, xp_reward=5, color=(100, 80, 60),
                        sprite_name='enemy_werewolf', stage_folder=stage_folder)
        self.enemy_type = "Werewolf"


class WitchEnemy(Enemy):
    """Witch - Casts spells from distance."""

    def __init__(self, x, y, stage_folder=None):
        super().__init__(x, y, radius=14, speed=70, health=25,
                        damage=20, xp_reward=6, color=(100, 50, 150),
                        sprite_name='enemy_witch', stage_folder=stage_folder)
        self.enemy_type = "Witch"
        self.attack_range = 200


class GolemEnemy(Enemy):
    """Stone Golem - Very slow but extremely tough."""

    def __init__(self, x, y, stage_folder=None):
        super().__init__(x, y, radius=28, speed=35, health=60,
                        damage=25, xp_reward=8, color=(120, 120, 130),
                        sprite_name='enemy_golem', stage_folder=stage_folder)
        self.enemy_type = "Golem"


class BansheeEnemy(Enemy):
    """Banshee - Flying enemy that phases."""

    def __init__(self, x, y, stage_folder=None):
        super().__init__(x, y, radius=15, speed=110, health=20,
                        damage=22, xp_reward=7, color=(180, 100, 255),
                        sprite_name='enemy_banshee', stage_folder=stage_folder)
        self.enemy_type = "Banshee"


class DemonEnemy(Enemy):
    """Demon - Fire-based enemy."""

    def __init__(self, x, y, stage_folder=None):
        super().__init__(x, y, radius=17, speed=95, health=30,
                        damage=20, xp_reward=6, color=(255, 100, 50),
                        sprite_name='enemy_demon', stage_folder=stage_folder)
        self.enemy_type = "Demon"


class ShadowEnemy(Enemy):
    """Shadow - Very fast, low HP."""

    def __init__(self, x, y, stage_folder=None):
        super().__init__(x, y, radius=10, speed=160, health=8,
                        damage=10, xp_reward=4, color=(40, 40, 60),
                        sprite_name='enemy_shadow', stage_folder=stage_folder)
        self.enemy_type = "Shadow"


class MummyEnemy(Enemy):
    """Mummy - Slow, shoots projectiles."""

    def __init__(self, x, y, stage_folder=None):
        super().__init__(x, y, radius=16, speed=60, health=40,
                        damage=15, xp_reward=5, color=(200, 180, 120),
                        sprite_name='enemy_mummy', stage_folder=stage_folder)
        self.enemy_type = "Mummy"


class HarpyEnemy(Enemy):
    """Harpy - Flying enemy with swoop attacks."""

    def __init__(self, x, y, stage_folder=None):
        super().__init__(x, y, radius=13, speed=140, health=15,
                        damage=12, xp_reward=4, color=(150, 100, 80),
                        sprite_name='enemy_harpy', stage_folder=stage_folder)
        self.enemy_type = "Harpy"
        self.swooping = False


class LizardmanEnemy(Enemy):
    """Lizardman - Amphibious warrior."""

    def __init__(self, x, y, stage_folder=None):
        super().__init__(x, y, radius=15, speed=100, health=28,
                        damage=16, xp_reward=5, color=(80, 150, 80),
                        sprite_name='enemy_lizardman', stage_folder=stage_folder)
        self.enemy_type = "Lizardman"


class CultistEnemy(Enemy):
    """Cultist - Summons other enemies."""

    def __init__(self, x, y, stage_folder=None):
        super().__init__(x, y, radius=14, speed=75, health=22,
                        damage=14, xp_reward=7, color=(80, 50, 100),
                        sprite_name='enemy_cultist', stage_folder=stage_folder)
        self.enemy_type = "Cultist"
        self.summon_timer = 10


class RevenantEnemy(Enemy):
    """Revenant - Powerful undead warrior."""

    def __init__(self, x, y, stage_folder=None):
        super().__init__(x, y, radius=20, speed=85, health=45,
                        damage=25, xp_reward=10, color=(60, 80, 100),
                        sprite_name='enemy_revenant', stage_folder=stage_folder)
        self.enemy_type = "Revenant"


class EnemySpawner:
    """
    Manages enemy spawning with increasing difficulty.
    Supports multiple stages with different enemy pools.
    """

    def __init__(self, screen_width, screen_height, stage_manager=None):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.spawn_timer = 0
        self.spawn_interval = 3.0  # Further increased to reduce spawning
        self.difficulty_timer = 0
        self.difficulty_increase_interval = 20.0  # Further increased for slower difficulty scaling
        self.max_enemies = 20  # Further reduced for better performance
        self.current_difficulty = 1
        self.elapsed_time = 0
        self.stage_manager = stage_manager  # For stage-based enemy selection

    def update(self, dt, player_pos):
        """
        Update spawner and potentially spawn new enemies.

        Args:
            dt: Delta time in seconds
            player_pos: (x, y) tuple of player position

        Returns:
            list: List of newly spawned enemies
        """
        new_enemies = []
        self.elapsed_time += dt

        # Increase difficulty over time - SLOWER scaling for less difficulty
        self.difficulty_timer += dt
        if self.difficulty_timer >= self.difficulty_increase_interval:
            self.difficulty_timer = 0
            self.current_difficulty += 1
            # Spawn slower (was -0.08, now -0.05)
            self.spawn_interval = max(0.5, self.spawn_interval - 0.05)
            # Allow fewer enemies on screen (was +8, now +5)
            self.max_enemies = min(40, self.max_enemies + 5)

        # Spawn enemies
        self.spawn_timer += dt
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_timer = 0
            new_enemies = self.spawn_wave(player_pos)

        return new_enemies
    
    def spawn_wave(self, player_pos):
        """
        Spawn a wave of enemies around the player.

        Args:
            player_pos: (x, y) tuple of player position

        Returns:
            list: List of spawned enemies
        """
        enemies = []
        # Spawn even fewer enemies per wave to reduce lag
        # Max reduced from 10 to 6
        num_enemies = min(int(self.current_difficulty * 0.5) + 1, 6)
        
        # Only spawn if we haven't reached max enemies
        for _ in range(num_enemies):
            # Spawn at random position around player (outside screen)
            angle = random.uniform(0, 2 * math.pi)
            spawn_distance = max(self.screen_width, self.screen_height) / 2 + 100

            x = player_pos[0] + math.cos(angle) * spawn_distance
            y = player_pos[1] + math.sin(angle) * spawn_distance

            # Choose enemy type based on difficulty
            enemy = self.choose_enemy_type(x, y)
            enemies.append(enemy)

        return enemies
    
    def choose_enemy_type(self, x, y):
        """
        Choose enemy type based on current difficulty and stage.

        Args:
            x, y: Spawn position

        Returns:
            Enemy: New enemy instance
        """
        # Determine stage folder from stage_manager
        stage_folder = None
        if self.stage_manager and self.stage_manager.current_stage:
            # Map stage name to folder
            stage_name_to_folder = {
                "Mad Forest": "stage_1",
                "Inlaid Library": "stage_2",
                "Dairy Plant": "stage_3",
                "Gallo Tower": "stage_4",
                "Bone Zone": "stage_5",
            }
            stage_folder = stage_name_to_folder.get(self.stage_manager.current_stage.name)

        # Use stage-based selection if stage_manager is available
        if self.stage_manager and self.stage_manager.current_stage:
            enemy_class_name = self.stage_manager.get_enemy_for_difficulty(self.current_difficulty)
        else:
            # Fallback to old behavior
            rand = random.random()
            if self.current_difficulty < 3:
                return BasicEnemy(x, y, stage_folder)
            elif self.current_difficulty < 6:
                if rand < 0.40:
                    return BasicEnemy(x, y, stage_folder)
                elif rand < 0.65:
                    return FastEnemy(x, y, stage_folder)
                elif rand < 0.80:
                    return SwarmingEnemy(x, y, stage_folder)
                else:
                    return SkeletonEnemy(x, y, stage_folder)
            elif self.current_difficulty < 10:
                if rand < 0.20:
                    return BasicEnemy(x, y, stage_folder)
                elif rand < 0.35:
                    return FastEnemy(x, y, stage_folder)
                elif rand < 0.45:
                    return SwarmingEnemy(x, y, stage_folder)
                elif rand < 0.55:
                    return TankEnemy(x, y, stage_folder)
                elif rand < 0.65:
                    return SkeletonEnemy(x, y, stage_folder)
                elif rand < 0.75:
                    return ZombieEnemy(x, y, stage_folder)
                elif rand < 0.85:
                    return GhostEnemy(x, y, stage_folder)
                else:
                    return WerewolfEnemy(x, y, stage_folder)
            elif self.current_difficulty < 15:
                if rand < 0.15:
                    return BasicEnemy(x, y, stage_folder)
                elif rand < 0.25:
                    return FastEnemy(x, y, stage_folder)
                elif rand < 0.35:
                    return SwarmingEnemy(x, y, stage_folder)
                elif rand < 0.45:
                    return TankEnemy(x, y, stage_folder)
                elif rand < 0.55:
                    return SkeletonEnemy(x, y, stage_folder)
                elif rand < 0.65:
                    return ZombieEnemy(x, y, stage_folder)
                elif rand < 0.72:
                    return GhostEnemy(x, y, stage_folder)
                elif rand < 0.78:
                    return WerewolfEnemy(x, y, stage_folder)
                elif rand < 0.84:
                    return WitchEnemy(x, y, stage_folder)
                elif rand < 0.90:
                    return DemonEnemy(x, y, stage_folder)
                else:
                    return ShadowEnemy(x, y, stage_folder)
            else:
                if rand < 0.10:
                    return BasicEnemy(x, y, stage_folder)
                elif rand < 0.18:
                    return FastEnemy(x, y, stage_folder)
                elif rand < 0.26:
                    return SwarmingEnemy(x, y, stage_folder)
                elif rand < 0.34:
                    return TankEnemy(x, y, stage_folder)
                elif rand < 0.42:
                    return SkeletonEnemy(x, y, stage_folder)
                elif rand < 0.49:
                    return ZombieEnemy(x, y, stage_folder)
                elif rand < 0.55:
                    return GhostEnemy(x, y, stage_folder)
                elif rand < 0.61:
                    return WerewolfEnemy(x, y, stage_folder)
                elif rand < 0.66:
                    return WitchEnemy(x, y, stage_folder)
                elif rand < 0.71:
                    return GolemEnemy(x, y, stage_folder)
                elif rand < 0.76:
                    return BansheeEnemy(x, y, stage_folder)
                elif rand < 0.81:
                    return DemonEnemy(x, y, stage_folder)
                elif rand < 0.85:
                    return ShadowEnemy(x, y, stage_folder)
                elif rand < 0.89:
                    return MummyEnemy(x, y, stage_folder)
                elif rand < 0.92:
                    return HarpyEnemy(x, y, stage_folder)
                elif rand < 0.95:
                    return LizardmanEnemy(x, y, stage_folder)
                elif rand < 0.97:
                    return CultistEnemy(x, y, stage_folder)
                else:
                    return RevenantEnemy(x, y, stage_folder)

        # Spawn enemy based on class name from stage system
        enemy_map = {
            "BasicEnemy": BasicEnemy,
            "FastEnemy": FastEnemy,
            "TankEnemy": TankEnemy,
            "SwarmingEnemy": SwarmingEnemy,
            "SkeletonEnemy": SkeletonEnemy,
            "ZombieEnemy": ZombieEnemy,
            "GhostEnemy": GhostEnemy,
            "WerewolfEnemy": WerewolfEnemy,
            "WitchEnemy": WitchEnemy,
            "GolemEnemy": GolemEnemy,
            "BansheeEnemy": BansheeEnemy,
            "DemonEnemy": DemonEnemy,
            "ShadowEnemy": ShadowEnemy,
            "MummyEnemy": MummyEnemy,
            "HarpyEnemy": HarpyEnemy,
            "LizardmanEnemy": LizardmanEnemy,
            "CultistEnemy": CultistEnemy,
            "RevenantEnemy": RevenantEnemy,
        }

        enemy_class = enemy_map.get(enemy_class_name, BasicEnemy)
        return enemy_class(x, y, stage_folder)
