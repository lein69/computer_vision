"""
Main Game Engine - Coordinates all game systems.
Vampire Survivors clone with full feature set.
"""

import pygame
import cv2
import numpy as np
import random
import math
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))

from src.entities.player import Player
from src.entities.enemy import EnemySpawner
from src.entities.weapon import WeaponManager, Projectile, MagicWand, Knife, Fireball, IceShard, LightningOrb, Axe, Cross, KingBible, SantaWater, LightningRing, Runetracer, Garlic
from src.systems.hand_detector import HandDetector
from src.systems.evolution import EvolutionSystem
from src.systems.boss_system import BossSpawner
from src.systems.treasure_chest import ChestManager
from src.systems.damage_numbers import DamageNumberManager
from src.systems.stage_items import StageItemManager
from src.systems.character_system import CharacterManager
from src.systems.arcana_system import ArcanaManager
from src.systems.powerup_system import PowerUpManager
from src.systems.stage_system import StageManager
from src.systems.ability_system import AbilitySystem
from src.systems.two_hand_gesture import TwoHandGestureDetector
from src.core.input_manager import InputManager
from src.core.renderer import Renderer


class Game:
    """Main game engine for Vampire Survivors clone."""

    def __init__(self, screen_width=1280, screen_height=720):
        pygame.init()
        pygame.mixer.init()  # Initialize mixer for music
        
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.screen = pygame.display.set_mode((screen_width, screen_height))
        pygame.display.set_caption("Vampire Survivors - Hand Gesture Control")

        self.clock = pygame.time.Clock()
        self.fps = 60
        self.dt = 0
        self.running = True

        # Game states: 'menu', 'stage_select', 'ability_select', 'playing', 'paused', 'level_up', 'game_over', 'stage_clear'
        self.game_state = 'menu'

        # Music tracking
        self.menu_music_playing = False
        self.stage_music_playing = False
        self.menu_music_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'music', 'background-music.mp3')
        self.stage_music_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'music', 'Stage-music.mp3')

        # Game state
        self.score = 0
        self.survival_time = 0
        self.kill_count = 0
        self.camera_offset = [0, 0]
        self.camera_smoothing = 5.0

        # Game objects
        world_width = 2400
        world_height = 2400
        self.player = None
        self.weapon_manager = None
        self.enemy_spawner = None
        self.enemies = []
        self.dying_enemies = []  # Enemies with death animation
        self.xp_orbs = []
        self.hit_effects = []

        # Level up choices
        self.level_up_choices = []
        self.selected_choice = -1
        self.level_up_card_rects = []

        # Passive/item-style stats inspired by Vampire Survivors
        self.xp_pickup_range = 100
        self.owned_passives = []  # List of owned passive items

        # New Systems
        self.stage_manager = StageManager()  # Create stage_manager FIRST
        self.evolution_system = EvolutionSystem()
        self.boss_spawner = BossSpawner(self.screen_width, self.screen_height, self.stage_manager)
        self.chest_manager = ChestManager()
        self.damage_numbers = DamageNumberManager()
        self.stage_items = StageItemManager()
        self.character_manager = CharacterManager()
        self.arcana_manager = ArcanaManager()
        self.powerup_manager = PowerUpManager()
        self.ability_system = AbilitySystem()
        self.two_hand_detector = TwoHandGestureDetector()

        # Load saved PowerUps
        self.powerup_manager.load_progress()

        # Frozen state (from Clock item)
        self.enemies_frozen = False
        self.freeze_timer = 0

        # Hand detector
        self.hand_detector = HandDetector()
        self.cap = cv2.VideoCapture(0)
        self.camera_frame = None
        self.show_camera = True
        self.camera_preview_rect = (10, screen_height - 170, 160, 120)

        # Boss tracking
        self.boss_alive = False
        self.boss_defeated_this_run = False

        # Input manager
        self.input_manager = InputManager()

        # Renderer
        self.renderer = Renderer(self.screen, screen_width, screen_height)
        self.menu_button_rect = None
        self.level_up_rects = []
        self.pause_rects = None
        
        # Ability selection
        self.selected_ability_indices = []
        self.ability_card_rects = []
        self.ability_confirm_rect = None
        self.ability_back_rect = None
        
        # Ability definitions for selection screen
        self.available_abilities = [
            {
                'name': 'Holy Shield',
                'description': 'Reduces 80% damage\nfor 5 seconds',
                'gesture': 'both_fists',
                'cooldown': 25,
                'color': (255, 215, 0),
            },
            {
                'name': 'Radiant Burst',
                'description': 'AoE damage around\nplayer (150 radius)',
                'gesture': 'both_open',
                'cooldown': 20,
                'color': (255, 150, 50),
            },
            {
                'name': 'Domain Expansion',
                'description': 'Unlimited Void -\nFreeze & damage ALL\nenemies (300 radius)',
                'gesture': 'both_point',
                'cooldown': 60,
                'color': (150, 100, 255),
            },
            {
                'name': 'Shadow Clone',
                'description': 'Ninja Art - Create 3\nclones that auto-fire\nfor 15 seconds',
                'gesture': 'fist_and_open',
                'cooldown': 45,
                'color': (100, 200, 255),
            },
        ]
        
        # Shadow clones
        self.shadow_clones = []
        self.clone_timer = 0
        
    def run(self):
        """Main game loop."""
        while self.running:
            self.handle_events()
            if self.game_state == 'playing':
                self.update()
            self.draw()
            self.dt = self.clock.tick(self.fps) / 1000.0
            
        self.cleanup()
        
    def handle_events(self):
        """Handle Pygame events."""
        for event in pygame.event.get():
            action = self.input_manager.handle_event(event)
            
            if action == 'quit':
                if self.game_state == 'menu':
                    self.running = False
                elif self.game_state == 'playing':
                    self.game_state = 'paused'
                elif self.game_state == 'paused':
                    self.reset_game_state()
                    self.game_state = 'menu'  # ESC từ pause → về menu
                elif self.game_state == 'game_over':
                    self.reset_game_state()
                    self.game_state = 'menu'
                    
            elif self.game_state == 'stage_clear':
                if hasattr(self, 'stage_clear_rects'):
                    next_rect, menu_rect = self.stage_clear_rects
                    if next_rect.collidepoint(self.input_manager.mouse_pos):
                        # Go to next stage
                        self.game_state = 'stage_select'
                    elif menu_rect.collidepoint(self.input_manager.mouse_pos):
                        self.reset_game_state()
                        self.game_state = 'menu'
                    
            elif action == 'pause':
                if self.game_state == 'playing':
                    self.game_state = 'paused'
                elif self.game_state == 'paused':
                    self.game_state = 'playing'
                    
            elif action == 'toggle_camera':
                self.show_camera = not self.show_camera

            # Ability shortcuts: Q = Ability 1, E = Ability 2
            # Ability shortcuts: Q = Ability 1, E = Ability 2, R = Ability 3
            elif action == 'ability_1' and self.game_state == 'playing':
                self.activate_ability_slot(0)
                burst_info = self.ability_system.update(0)
                if burst_info:
                    self._process_ability_effect(burst_info)
            elif action == 'ability_2' and self.game_state == 'playing':
                self.activate_ability_slot(1)
                burst_info = self.ability_system.update(0)
                if burst_info:
                    self._process_ability_effect(burst_info)
            elif action == 'ability_3' and self.game_state == 'playing':
                self.activate_ability_slot(2)
                burst_info = self.ability_system.update(0)
                if burst_info:
                    self._process_ability_effect(burst_info)
                
            elif action == 'restart' and self.game_state == 'game_over':
                self.restart()
                
            # Level up selection
            elif action in ['select_1', 'select_2', 'select_3'] and self.game_state == 'level_up':
                index = int(action.split('_')[1]) - 1
                self.select_buff(index)
                
            elif action == 'mouse_click':
                if self.game_state == 'menu':
                    if self.menu_button_rect and self.menu_button_rect.collidepoint(self.input_manager.mouse_pos):
                        self.stop_menu_music()
                        self.game_state = 'stage_select'
                elif self.game_state == 'stage_select':
                    if hasattr(self, 'stage_select_rects'):
                        for i, rect in enumerate(self.stage_select_rects):
                            if rect.collidepoint(self.input_manager.mouse_pos):
                                stages = self.stage_manager.get_stage_list()
                                if i < len(stages) and stages[i].unlocked:
                                    self.stage_manager.select_stage(stages[i].name)
                                    # Reset selected abilities when coming back to stage select
                                    self.selected_ability_indices = []
                                    self.game_state = 'ability_select'  # Go to ability select
                                break
                    if hasattr(self, 'back_to_menu_rect') and self.back_to_menu_rect.collidepoint(self.input_manager.mouse_pos):
                        self.game_state = 'menu'

                elif self.game_state == 'ability_select':
                    if hasattr(self, 'ability_card_rects'):
                        for i, rect in enumerate(self.ability_card_rects):
                            if rect.collidepoint(self.input_manager.mouse_pos):
                                # Toggle selection (max 2)
                                if i in self.selected_ability_indices:
                                    self.selected_ability_indices.remove(i)
                                elif len(self.selected_ability_indices) < 2:
                                    self.selected_ability_indices.append(i)
                                break
                    if hasattr(self, 'ability_confirm_rect') and self.ability_confirm_rect.collidepoint(self.input_manager.mouse_pos):
                        if len(self.selected_ability_indices) >= 1:
                            # Save selected abilities before start_game resets them
                            saved_abilities = []
                            for ability_idx in self.selected_ability_indices:
                                ability_name = self.available_abilities[ability_idx]['name']
                                saved_abilities.append(ability_name)

                            # Store for start_game to use
                            self._pending_abilities = saved_abilities

                            # Now start the game
                            self.start_game()
                    if hasattr(self, 'ability_back_rect') and self.ability_back_rect.collidepoint(self.input_manager.mouse_pos):
                        self.game_state = 'stage_select'
                        
                elif self.game_state == 'playing':
                    # Skip Boss button - DISABLED TEMPORARILY
                    # if hasattr(self, 'skip_boss_rect') and self.skip_boss_rect.collidepoint(self.input_manager.mouse_pos):
                    #     self.skip_boss()
                    # Skip to Boss button - DISABLED TEMPORARILY
                    # elif hasattr(self, 'skip_to_boss_rect') and self.skip_to_boss_rect.collidepoint(self.input_manager.mouse_pos):
                    #     self.skip_to_boss()
                    pass
                elif self.game_state == 'level_up':
                    for i, rect in enumerate(self.level_up_rects):
                        if rect.collidepoint(self.input_manager.mouse_pos):
                            self.select_buff(i)
                            break
                elif self.game_state == 'paused':
                    if self.pause_rects:
                        resume_rect, quit_rect = self.pause_rects
                        if resume_rect.collidepoint(self.input_manager.mouse_pos):
                            self.game_state = 'playing'
                        elif quit_rect.collidepoint(self.input_manager.mouse_pos):
                            self.reset_game_state()
                            self.game_state = 'menu'
    
    def update(self):
        """Update game state."""
        self.survival_time += self.dt
        self.input_manager.update(self.dt)

        # Get hand gesture data
        ret, self.camera_frame = self.cap.read()
        if ret:
            self.camera_frame = cv2.flip(self.camera_frame, 1)
            gesture_data = self.hand_detector.detect_hand(self.camera_frame)
            gesture_action = self.input_manager.process_gesture(gesture_data)

            if gesture_action == 'pause':
                self.game_state = 'paused'
            elif gesture_data["gesture"] == "shield":
                self.player.activate_shield()

            # Detect two-hand abilities
            hands = gesture_data.get("hands", [])
            if len(hands) >= 2:
                two_hand_gesture = self.two_hand_detector.detect(hands)
                if two_hand_gesture != "none":
                    # Try to activate ability by gesture
                    for i, ability in enumerate(self.ability_system.selected_abilities):
                        if ability and ability.gesture == two_hand_gesture and ability.is_ready():
                            self.activate_ability_slot(i)
                            break

        # Get movement vector (WASD or gesture)
        movement = self.input_manager.get_movement_vector()

        # Update player
        aura_result = self.player.update(self.dt, movement)

        # Handle aura damage (Tank build + Garlic)
        if aura_result == 'aura_damage' and self.player.aura_radius > 0:
            self.apply_aura_damage()

        # Update freeze timer (Clock item)
        if self.enemies_frozen:
            self.freeze_timer -= self.dt
            if self.freeze_timer <= 0:
                self.enemies_frozen = False

        # Update camera
        target_camera_x = self.player.x - self.screen_width // 2
        target_camera_y = self.player.y - self.screen_height // 2
        self.camera_offset[0] += (target_camera_x - self.camera_offset[0]) * self.camera_smoothing * self.dt
        self.camera_offset[1] += (target_camera_y - self.camera_offset[1]) * self.camera_smoothing * self.dt

        # Update weapons and auto-fire
        self.weapon_manager.update(self.dt, self.enemies)

        # Update projectiles and check hits
        self.update_projectiles()

        # Update boss spawner
        try:
            boss = self.boss_spawner.update(self.dt, (self.player.x, self.player.y), self.survival_time)
            if boss:
                self.enemies.append(boss)
                self.boss_alive = True
        except Exception as e:
            pass  # Skip boss spawn if error

        # Check if boss was defeated (check both enemies and dying_enemies)
        if self.boss_alive:
            boss_in_enemies = any(hasattr(e, 'boss_type') for e in self.enemies)
            boss_in_dying = any(hasattr(e, 'boss_type') for e in self.dying_enemies)
            boss_exists = boss_in_enemies or boss_in_dying
            
            # Only trigger stage clear if boss is truly gone (not in dying_enemies anymore)
            if not boss_exists and not boss_in_dying:
                # Boss was defeated and death animation done!
                self.boss_alive = False
                self.boss_defeated_this_run = True
                self.game_state = 'stage_clear'

        # Update enemies (skip if frozen)
        player_pos = (self.player.x, self.player.y)
        # Tăng tỉ lệ spawn ở đầu game (boost 1.5x trong 2 phút đầu) để game kịch tính hơn
        spawn_boost = 1.5 if self.survival_time < 120 else 1.2
        new_enemies = self.enemy_spawner.update(self.dt * spawn_boost, player_pos)
        self.enemies.extend(new_enemies)

        for enemy in self.enemies:
            if not self.enemies_frozen:
                # Boss and regular enemies both update
                enemy.update(self.dt, player_pos)
            self.check_enemy_player_collision(enemy)

        # Update enemy status effects
        self.update_enemies_status()

        # Update XP orbs
        self.update_xp_orbs()

        # Update abilities (cooldown only, effects handled in activate_ability_slot)
        burst_info = self.ability_system.update(self.dt)
        
        # Process ability effects from ability system
        if burst_info:
            if burst_info.get('type') == 'burst':
                self.apply_radiant_burst(burst_info)
            elif burst_info.get('type') == 'domain':
                self.apply_domain_expansion(burst_info)
            elif burst_info.get('type') == 'shadow_clone':
                self.create_shadow_clones()

        # Update stage items
        collected_items = self.stage_items.update(self.dt, player_pos, self.survival_time)
        self.process_stage_items(collected_items)

        # Update treasure chests
        chest_rewards = self.chest_manager.update(self.dt, player_pos)
        if chest_rewards:
            self.process_chest_rewards(chest_rewards)

        # Update damage numbers
        self.damage_numbers.update(self.dt)

        # Update shadow clones
        self.update_shadow_clones(self.dt, self.enemies)

        # Update hit effects
        self.update_hit_effects()

        # Update dying enemies (death animation)
        self.update_dying_enemies()
    
    def update_dying_enemies(self):
        """Update dying enemies - red flash and fade out."""
        to_remove = []
        for enemy in self.dying_enemies:
            enemy.death_timer -= self.dt
            if enemy.death_timer <= 0:
                to_remove.append(enemy)
        
        for enemy in to_remove:
            self.dying_enemies.remove(enemy)
    
    def update_projectiles(self):
        """Update projectiles and check hits."""
        active_projectiles = self.weapon_manager.projectiles[:]

        for proj in active_projectiles:
            expired = proj.update(self.dt)

            hit = False
            hit_enemies = []  # Track hit enemies for piercing

            for enemy in self.enemies[:]:
                # Skip bosses that are dying
                if hasattr(enemy, 'is_dying') and enemy.is_dying:
                    continue

                # Skip if already hit by this piercing projectile
                if proj.piercing and enemy in hit_enemies:
                    continue

                dx = proj.x - enemy.x
                dy = proj.y - enemy.y
                distance = np.sqrt(dx**2 + dy**2)

                if distance < enemy.radius + proj.radius:
                    # Apply damage with build multipliers
                    final_damage = proj.damage * self.player.damage_multiplier

                    # Critical hit check
                    is_critical = random.random() < self.player.critical_chance
                    if is_critical:
                        final_damage *= self.player.critical_damage

                    died = enemy.take_damage(final_damage)

                    # Show damage number
                    self.damage_numbers.add_damage(enemy.x, enemy.y, final_damage, is_critical)

                    # Apply special effects
                    self.apply_projectile_effects(proj, enemy)

                    if died:
                        self.score += enemy.xp_reward
                        self.kill_count += 1
                        self.spawn_xp_orb(enemy.x, enemy.y, enemy.xp_reward)
                        self.player.add_combo_kill()

                        # Add to dying enemies for death animation (red flash + fade)
                        enemy.death_timer = 0.4  # 400ms death animation
                        enemy.original_color = enemy.color if hasattr(enemy, 'color') else (255, 0, 0)
                        self.dying_enemies.append(enemy)
                        self.enemies.remove(enemy)

                        # Split shot - create 3 new projectiles
                        if proj.can_split:
                            for split_angle in [-30, 0, 30]:
                                rad = math.radians(math.degrees(math.atan2(proj.direction[1], proj.direction[0])) + split_angle)
                                new_proj = Projectile(
                                    enemy.x, enemy.y,
                                    (math.cos(rad), math.sin(rad)),
                                    proj.speed, proj.damage * 0.5,
                                    radius=proj.radius * 0.7, color=proj.color,
                                    duration=1.5
                                )
                                self.weapon_manager.projectiles.append(new_proj)

                    hit_enemies.append(enemy)
                    hit = True

                    # If not piercing, stop after first hit
                    if not proj.piercing:
                        break

            if hit or expired:
                if proj in self.weapon_manager.projectiles:
                    self.weapon_manager.projectiles.remove(proj)
    
    def apply_projectile_effects(self, proj, enemy):
        """Apply special projectile effects to enemy."""
        # Fire DOT
        if proj.fire_dot > 0:
            if not hasattr(enemy, 'burning'):
                enemy.burning = 0
                enemy.burn_timer = 0
            enemy.burning += proj.fire_dot
            enemy.burn_timer = proj.fire_duration
        
        # Ice slow
        if proj.ice_slow > 0:
            if not hasattr(enemy, 'slowed'):
                enemy.original_speed = enemy.speed
            enemy.slowed = True
            enemy.speed = enemy.original_speed * (1 - proj.ice_slow)
            enemy.slow_timer = proj.ice_slow_duration
        
        # Lightning chain
        if proj.chain_count > 0:
            self.apply_lightning_chain(enemy, proj.damage * 0.5, proj.chain_count, proj.chain_range)
    
    def apply_aura_damage(self):
        """Apply aura damage to nearby enemies (Tank build)."""
        for enemy in self.enemies[:]:
            dx = enemy.x - self.player.x
            dy = enemy.y - self.player.y
            distance = np.sqrt(dx**2 + dy**2)
            
            if distance < self.player.aura_radius:
                died = enemy.take_damage(self.player.aura_damage)
                if died:
                    self.score += enemy.xp_reward
                    self.spawn_xp_orb(enemy.x, enemy.y, enemy.xp_reward)
                    self.enemies.remove(enemy)
    
    def apply_lightning_chain(self, source_enemy, damage, chains, chain_range):
        """Apply chain lightning to nearby enemies."""
        current_target = source_enemy
        hit_enemies = [source_enemy]
        
        for _ in range(chains):
            # Find nearest enemy not yet hit
            nearest = None
            nearest_dist = chain_range
            
            for enemy in self.enemies:
                if enemy in hit_enemies:
                    continue
                    
                dx = enemy.x - current_target.x
                dy = enemy.y - current_target.y
                distance = np.sqrt(dx**2 + dy**2)
                
                if distance < nearest_dist:
                    nearest_dist = distance
                    nearest = enemy
            
            if nearest:
                # Chain to this enemy
                died = nearest.take_damage(damage)
                hit_enemies.append(nearest)
                current_target = nearest
                
                # Lightning visual (smaller)
                self.hit_effects.append({
                    'x': (current_target.x + source_enemy.x) / 2,
                    'y': (current_target.y + source_enemy.y) / 2,
                    'radius': 3, 'max_radius': 8, 'alpha': 180,
                    'color': (255, 255, 100), 'type': 'flash'
                })
                
                if died:
                    self.score += nearest.xp_reward
                    self.spawn_xp_orb(nearest.x, nearest.y, nearest.xp_reward)
                    self.enemies.remove(nearest)
    
    def update_enemies_status(self):
        """Update enemy status effects (burning, slowed)."""
        for enemy in self.enemies:
            # Fire DOT
            if hasattr(enemy, 'burning') and enemy.burning > 0:
                enemy.burn_timer -= self.dt
                if enemy.burn_timer > 0:
                    died = enemy.take_damage(enemy.burning * self.dt)
                    if died:
                        if enemy in self.enemies:
                            self.score += enemy.xp_reward
                            self.spawn_xp_orb(enemy.x, enemy.y, enemy.xp_reward)
                            # Thêm hiệu ứng chết cho boss nếu chết vì bị đốt
                            enemy.death_timer = 0.4
                            enemy.original_color = getattr(enemy, 'color', (255, 0, 0))
                            if hasattr(enemy, 'boss_type'):
                                self.dying_enemies.append(enemy)
                            self.enemies.remove(enemy)
                else:
                    enemy.burning = 0
            
            # Ice slow expiry
            if hasattr(enemy, 'slowed') and enemy.slowed:
                enemy.slow_timer -= self.dt
                if enemy.slow_timer <= 0:
                    enemy.slowed = False
                    enemy.speed = enemy.original_speed
    
    def check_enemy_player_collision(self, enemy):
        """Check if enemy collided with player."""
        dx = enemy.x - self.player.x
        dy = enemy.y - self.player.y
        distance = np.sqrt(dx**2 + dy**2)
        
        if distance < enemy.radius + self.player.radius:
            # Apply damage reduction (Tank build)
            damage_reduction = self.player.damage_reduction
            
            # Standing still bonus (Tank)
            if self.player.standing_still_timer > 2.0:
                damage_reduction += self.player.standing_still_bonus
            
            final_damage = enemy.damage * (1 - damage_reduction)
            
            died = self.player.take_damage(final_damage)
            
            # Shockwave on hit (Tank)
            if self.player.shockwave_on_hit and not died:
                self.create_shockwave()
            
            if died:
                self.game_state = 'game_over'
    
    def create_shockwave(self):
        """Create shockwave around player (Tank build)."""
        shockwave_radius = self.player.shockwave_radius
        shockwave_damage = self.player.shockwave_damage
        
        for enemy in self.enemies[:]:
            dx = enemy.x - self.player.x
            dy = enemy.y - self.player.y
            distance = np.sqrt(dx**2 + dy**2)
            
            if distance < shockwave_radius:
                died = enemy.take_damage(shockwave_damage)
                if died:
                    self.score += enemy.xp_reward
                    self.spawn_xp_orb(enemy.x, enemy.y, enemy.xp_reward)
                    self.enemies.remove(enemy)
                
                # Push enemy back
                if distance > 0:
                    push_force = 50
                    enemy.x += (dx / distance) * push_force
                    enemy.y += (dy / distance) * push_force
        
        # Visual effect (smaller)
        self.hit_effects.append({
            'x': self.player.x, 'y': self.player.y,
            'radius': 5, 'max_radius': min(shockwave_radius, 80),
            'alpha': 150, 'color': (100, 150, 255), 'type': 'ring'
        })
    
    def spawn_xp_orb(self, x, y, amount):
        """Spawn an XP orb."""
        self.xp_orbs.append({'x': x, 'y': y, 'amount': amount, 'radius': 6, 'age': 0})

    def skip_boss(self):
        """Skip boss - instantly defeat boss and show stage clear."""
        # Remove boss from enemies
        self.enemies = [e for e in self.enemies if not hasattr(e, 'boss_type')]
        self.boss_alive = False
        self.boss_defeated_this_run = True
        
        # Show stage clear
        self.game_state = 'stage_clear'

    def skip_to_boss(self):
        """Skip first 5 minutes to spawn boss immediately."""
        try:
            # Check if all necessary objects are initialized
            if not hasattr(self, 'player') or self.player is None:
                return
            if not hasattr(self, 'boss_spawner') or self.boss_spawner is None:
                return
            if not hasattr(self, 'enemies') or self.enemies is None:
                return
                
            # Spawn boss at a safe distance (300 pixels away at 45 degrees)
            import math
            angle = math.pi / 4
            dist = 300
            spawn_x = self.player.x + math.cos(angle) * dist
            spawn_y = self.player.y + math.sin(angle) * dist
            
            boss = self.boss_spawner._create_boss((spawn_x, spawn_y))
            
            if boss:
                self.enemies.append(boss)
                self.boss_alive = True
                self.survival_time = 300.0
                self.boss_spawner.boss_count = 1
                self.boss_spawner.boss_timer = 300.0
                self.boss_spawner.spawned_this_check = True
        except Exception as e:
            pass
        
    def update_xp_orbs(self):
        """Update XP orbs and check collection."""
        orbs_to_remove = []
        xp_pickup_range = getattr(self, 'xp_pickup_range', 100)
        
        # Health regeneration
        if self.player.health_regen > 0:
            self.player.health = min(self.player.health + self.player.health_regen * self.dt, self.player.max_health)
        
        for orb in self.xp_orbs:
            orb['age'] += self.dt
            
            dx = orb['x'] - self.player.x
            dy = orb['y'] - self.player.y
            distance = np.sqrt(dx**2 + dy**2)
            
            if distance < xp_pickup_range + orb['radius']:
                old_level = self.player.level
                leveled_up = self.player.gain_xp(orb['amount'])
                
                # Build XP
                if self.player.build:
                    build_leveled = self.player.add_build_xp(orb['amount'])
                    if build_leveled:
                        self.game_state = 'level_up'
                        self.generate_build_level_up_choices()
                
                if leveled_up and self.player.level > old_level:
                    self.game_state = 'level_up'
                    self.generate_level_up_choices()
                    
                orbs_to_remove.append(orb)
            elif distance < xp_pickup_range * 1.5:
                # Attract
                attraction_speed = 200
                if distance > 0:
                    dx /= distance
                    dy /= distance
                    orb['x'] -= dx * attraction_speed * self.dt
                    orb['y'] -= dy * attraction_speed * self.dt
                    
        for orb in orbs_to_remove:
            if orb in self.xp_orbs:
                self.xp_orbs.remove(orb)
    
    def update_hit_effects(self):
        """Update and remove expired hit effects."""
        effects_to_remove = []
        for effect in self.hit_effects:
            if effect.get('type') == 'particle':
                effect['x'] += effect.get('dx', 0) * self.dt
                effect['y'] += effect.get('dy', 0) * self.dt
                effect['alpha'] = max(0, effect['alpha'] - 200 * self.dt)
            else:
                effect['radius'] += 150 * self.dt
                effect['alpha'] = max(0, effect['alpha'] - 300 * self.dt)

            if effect['alpha'] <= 0:
                effects_to_remove.append(effect)

        for effect in effects_to_remove:
            self.hit_effects.remove(effect)

    def apply_radiant_burst(self, burst_info):
        """Apply Radiant Burst ability effect."""
        x = burst_info['x']
        y = burst_info['y']
        radius = burst_info['radius']
        damage = burst_info['damage']

        # Visual effect - expanding ring
        self.hit_effects.append({
            'x': x, 'y': y,
            'radius': 5, 'max_radius': radius,
            'alpha': 255, 'color': (255, 200, 100), 'type': 'ring'
        })

        # Second ring for more impact
        self.hit_effects.append({
            'x': x, 'y': y,
            'radius': 3, 'max_radius': radius * 0.7,
            'alpha': 200, 'color': (255, 255, 200), 'type': 'ring'
        })

        # Flash effect at center
        self.hit_effects.append({
            'x': x, 'y': y,
            'radius': 5, 'max_radius': 40,
            'alpha': 255, 'color': (255, 255, 255), 'type': 'flash'
        })

        # Damage enemies in radius
        enemies_hit = 0
        for enemy in self.enemies[:]:
            dx = enemy.x - x
            dy = enemy.y - y
            distance = np.sqrt(dx**2 + dy**2)

            if distance < radius:
                # Apply damage
                final_damage = damage * self.player.damage_multiplier
                if random.random() < self.player.critical_chance:
                    final_damage *= self.player.critical_damage

                died = enemy.take_damage(final_damage)

                # Show damage number
                is_critical = final_damage > damage
                self.damage_numbers.add_damage(enemy.x, enemy.y, final_damage, is_critical)

                # Knockback effect
                if distance > 0:
                    knockback_force = 30
                    enemy.x += (dx / distance) * knockback_force
                    enemy.y += (dy / distance) * knockback_force

                if died:
                    self.score += enemy.xp_reward
                    self.kill_count += 1
                    self.spawn_xp_orb(enemy.x, enemy.y, enemy.xp_reward)

                    enemy.death_timer = 0.3
                    self.dying_enemies.append(enemy)
                    self.enemies.remove(enemy)

                enemies_hit += 1

        return enemies_hit

    def activate_ability_slot(self, slot_index):
        """Activate an ability from a specific slot and process its effect."""
        if slot_index >= len(self.ability_system.selected_abilities):
            return

        ability = self.ability_system.selected_abilities[slot_index]
        if not ability or not ability.is_ready():
            return

        # Activate the ability - this sets _pending_burst in ability system
        ability.activate()
        
        # Immediately process the effect
        if hasattr(self.ability_system, '_pending_burst'):
            burst_info = self.ability_system._pending_burst
            del self.ability_system._pending_burst
            
            # Apply ability effects directly
            if ability.name == "Holy Shield":
                # Shield visual
                self.hit_effects.append({
                    'x': self.player.x, 'y': self.player.y,
                    'radius': 5, 'max_radius': 80,
                    'alpha': 200, 'color': (255, 215, 0), 'type': 'ring'
                })
            elif ability.name == "Radiant Burst":
                burst_info = {
                    'x': self.player.x,
                    'y': self.player.y,
                    'radius': 150,
                    'damage': 50,
                }
                self.apply_radiant_burst(burst_info)
            elif ability.name == "Domain Expansion":
                domain_info = {
                    'x': self.player.x,
                    'y': self.player.y,
                    'radius': 300,
                    'damage': 100,
                }
                self.apply_domain_expansion(domain_info)
            elif ability.name == "Shadow Clone":
                self.create_shadow_clones()

    def apply_domain_expansion(self, domain_info):
        """Domain Expansion - Unlimited Void effect with massive visuals."""
        x = domain_info['x']
        y = domain_info['y']
        radius = domain_info['radius']
        damage = domain_info['damage']

        # Visual effect 1: Massive expanding purple ring (Gojo's domain)
        self.hit_effects.append({
            'x': x, 'y': y,
            'radius': 10, 'max_radius': radius,
            'alpha': 255, 'color': (150, 100, 255), 'type': 'ring'
        })

        # Visual effect 2: Inner white ring
        self.hit_effects.append({
            'x': x, 'y': y,
            'radius': 8, 'max_radius': radius * 0.8,
            'alpha': 200, 'color': (200, 150, 255), 'type': 'ring'
        })

        # Visual effect 3: Multiple particle bursts
        for i in range(12):
            angle = (i / 12) * 2 * math.pi
            px = x + math.cos(angle) * radius * 0.5
            py = y + math.sin(angle) * radius * 0.5
            self.hit_effects.append({
                'x': px, 'y': py,
                'radius': 5, 'max_radius': 30,
                'alpha': 255, 'color': (255, 255, 255), 'type': 'flash'
            })

        # Visual effect 4: Screen flash (white overlay)
        self.hit_effects.append({
            'x': x, 'y': y,
            'radius': 5, 'max_radius': radius * 1.5,
            'alpha': 150, 'color': (200, 150, 255), 'type': 'ring'
        })

        # Visual effect 5: Floating particles (particles type)
        for i in range(20):
            angle = random.uniform(0, 2 * math.pi)
            dist = random.uniform(0, radius)
            px = x + math.cos(angle) * dist
            py = y + math.sin(angle) * dist
            self.hit_effects.append({
                'x': px, 'y': py,
                'dx': random.uniform(-20, 20),
                'dy': random.uniform(-20, 20),
                'radius': 3,
                'alpha': 255,
                'color': (180, 120, 255),
                'type': 'particle'
            })

        # Freeze ALL enemies in radius and deal massive damage
        frozen_timer = 3.0  # Freeze for 3 seconds

        for enemy in self.enemies[:]:
            dx = enemy.x - x
            dy = enemy.y - y
            distance = np.sqrt(dx**2 + dy**2)

            if distance < radius:
                # Apply massive damage
                final_damage = damage * self.player.damage_multiplier
                is_critical = random.random() < self.player.critical_chance
                if is_critical:
                    final_damage *= self.player.critical_damage

                died = enemy.take_damage(final_damage)

                # Show damage number (bigger for domain)
                self.damage_numbers.add_damage(enemy.x, enemy.y, final_damage, True)

                # Freeze enemy (set slowed to max)
                enemy.slowed = True
                enemy.speed = 0
                enemy.slow_timer = frozen_timer

                # Knockback enemies to edge of domain
                if distance > 0:
                    knockback = 50
                    enemy.x += (dx / distance) * knockback
                    enemy.y += (dy / distance) * knockback

                # If enemy died
                if died:
                    self.score += enemy.xp_reward
                    self.kill_count += 1
                    self.spawn_xp_orb(enemy.x, enemy.y, enemy.xp_reward)

                    enemy.death_timer = 0.5
                    self.dying_enemies.append(enemy)
                    self.enemies.remove(enemy)

    def create_shadow_clones(self):
        """Create Shadow Clones (Naruto style) - 3 clones that orbit and auto-fire."""
        num_clones = 3
        clone_duration = 15.0  # seconds

        # Smoke poof visual effect
        for i in range(num_clones):
            angle = (i / num_clones) * 2 * math.pi
            px = self.player.x + math.cos(angle) * 50
            py = self.player.y + math.sin(angle) * 50
            self.hit_effects.append({
                'x': px, 'y': py,
                'radius': 5, 'max_radius': 40,
                'alpha': 200, 'color': (200, 200, 200), 'type': 'flash'
            })

        # Create clones
        for i in range(num_clones):
            angle = (i / num_clones) * 2 * math.pi
            clone = {
                'x': self.player.x + math.cos(angle) * 50,
                'y': self.player.y + math.sin(angle) * 50,
                'angle': angle,
                'orbit_radius': 80,
                'orbit_speed': 2.0,  # radians per second
                'duration': clone_duration,
                'fire_timer': 0,
                'fire_rate': 0.8,  # fire every 0.8 seconds
                'damage': 20,
                'alpha': 180,  # semi-transparent
            }
            self.shadow_clones.append(clone)

        # Update player stats temporarily while clones are active
        self.clone_timer = clone_duration

    def update_shadow_clones(self, dt, enemies):
        """Update shadow clones - orbit player and auto-fire."""
        if not self.shadow_clones:
            return

        # Update clone timer
        self.clone_timer -= dt
        if self.clone_timer <= 0:
            # Time's up - remove all clones with poof effect
            for clone in self.shadow_clones:
                self.hit_effects.append({
                    'x': clone['x'], 'y': clone['y'],
                    'radius': 5, 'max_radius': 30,
                    'alpha': 150, 'color': (200, 200, 200), 'type': 'flash'
                })
            self.shadow_clones.clear()
            return

        # Update each clone
        clones_to_remove = []
        for clone in self.shadow_clones:
            clone['duration'] -= dt
            if clone['duration'] <= 0:
                clones_to_remove.append(clone)
                continue

            # Orbit around player
            clone['angle'] += clone['orbit_speed'] * dt
            clone['x'] = self.player.x + math.cos(clone['angle']) * clone['orbit_radius']
            clone['y'] = self.player.y + math.sin(clone['angle']) * clone['orbit_radius']

            # Auto-fire at nearest enemy
            clone['fire_timer'] -= dt
            if clone['fire_timer'] <= 0 and enemies:
                clone['fire_timer'] = clone['fire_rate']

                # Find nearest enemy
                nearest = None
                min_dist = float('inf')
                for enemy in enemies:
                    dx = enemy.x - clone['x']
                    dy = enemy.y - clone['y']
                    dist = np.sqrt(dx**2 + dy**2)
                    if dist < min_dist:
                        min_dist = dist
                        nearest = enemy

                if nearest and min_dist < 300:  # fire range
                    # Create projectile
                    dx = nearest.x - clone['x']
                    dy = nearest.y - clone['y']
                    dist = np.sqrt(dx**2 + dy**2)
                    if dist > 0:
                        dx /= dist
                        dy /= dist

                    proj = Projectile(
                        clone['x'], clone['y'],
                        (dx, dy),
                        speed=400,
                        damage=clone['damage'] * self.player.damage_multiplier,
                        radius=4,
                        color=(100, 200, 255, 180),
                        duration=1.5
                    )
                    self.weapon_manager.projectiles.append(proj)

        # Remove expired clones
        for clone in clones_to_remove:
            if clone in self.shadow_clones:
                self.shadow_clones.remove(clone)
                # Poof effect
                self.hit_effects.append({
                    'x': clone['x'], 'y': clone['y'],
                    'radius': 5, 'max_radius': 30,
                    'alpha': 150, 'color': (200, 200, 200), 'type': 'flash'
                })

    def process_stage_items(self, collected_items):
        """Process collected stage items."""
        for item in collected_items:
            effect = item.info["effect"]

            if effect == "kill_all":
                # Rosary - Kill all enemies on screen
                for enemy in self.enemies[:]:
                    if not hasattr(enemy, 'boss_type'):  # Don't kill bosses
                        self.score += enemy.xp_reward
                        self.kill_count += 1
                        self.spawn_xp_orb(enemy.x, enemy.y, enemy.xp_reward)
                        enemy.death_timer = 0.2
                        self.dying_enemies.append(enemy)
                self.enemies = [e for e in self.enemies if hasattr(e, 'boss_type')]

            elif effect == "collect_xp":
                # Vacuum - Collect all XP orbs
                for orb in self.xp_orbs[:]:
                    self.player.gain_xp(orb['amount'])
                    if self.player.build:
                        self.player.add_build_xp(orb['amount'])
                self.xp_orbs.clear()

            elif effect == "freeze_enemies":
                # Clock - Freeze all enemies
                self.enemies_frozen = True
                self.freeze_timer = 5.0

            elif effect == "passive_area":
                self.player.explosion_radius += 10
            elif effect == "passive_luck":
                self.player.critical_chance += 0.10
            elif effect == "passive_growth":
                pass  # Could add XP multiplier
            elif effect == "passive_duration":
                pass  # Could add duration bonus
            elif effect == "passive_curse":
                pass  # Could increase enemy stats

    def process_chest_rewards(self, rewards):
        """Process treasure chest rewards."""
        for reward in rewards:
            if reward == "weapon":
                # Unlock random weapon
                available = self.weapon_manager.get_available_weapon_names()
                if available:
                    weapon_name = random.choice(available)
                    self.weapon_manager.unlock_weapon(weapon_name)
            elif reward == "passive":
                # Give random passive
                passives = ["Spinach", "Wings", "Armor", "Hollow Heart", "Clover", "Crown"]
                passive = random.choice(passives)
                if passive not in self.owned_passives:
                    self.owned_passives.append(passive)
            elif reward == "xp":
                # Bonus XP
                self.player.gain_xp(50)
            elif reward == "evolution":
                # Check for evolution opportunities
                self.check_and_offer_evolutions()

    def check_and_offer_evolutions(self):
        """Check if any weapons can evolve and offer choices."""
        if not self.weapon_manager:
            return

        evolvable_weapons = []
        for weapon in self.weapon_manager.weapons:
            if weapon.level >= weapon.max_level and not getattr(weapon, 'evolved', False):
                evolution = self.evolution_system.check_evolution_available(
                    weapon.name, self.owned_passives
                )
                if evolution:
                    evolvable_weapons.append(evolution)

        if evolvable_weapons:
            # Offer evolution choice
            self.level_up_choices = [
                self.evolution_system.get_evolution_choice_card(evo)
                for evo in evolvable_weapons[:3]
            ]
            self.game_state = 'level_up'

    def select_buff(self, index):
        """Select a level-up buff or evolution."""
        if index < 0 or index >= len(self.level_up_choices):
            return

        choice = self.level_up_choices[index]

        # Check if it's an evolution
        if choice.get('is_evolution'):
            evolution_info = choice.get('evolution')
            weapon = self.weapon_manager.get_weapon(evolution_info['weapon'])
            if weapon:
                self.evolution_system.apply_evolution(weapon, self.weapon_manager, self.player)
        else:
            # Regular buff
            if 'apply' in choice:
                choice['apply']()
                if 'build' in choice:
                    self.player.add_build_tendency(choice['build'])

        self.game_state = 'playing'
        self.level_up_choices = []
    
    def _make_choice(self, name, description, icon_type, apply, color, build=None):
        """Small helper to keep choice creation readable."""
        return {
            "name": name,
            "description": description,
            "icon_type": icon_type,
            "apply": apply,
            "color": color,
            "build": build,
        }

    def _player_has_weapon(self, weapon_name):
        return self.weapon_manager and self.weapon_manager.has_weapon(weapon_name)

    def _player_can_unlock_more_weapons(self):
        return self.weapon_manager and len(self.weapon_manager.weapons) < 6

    def _get_level_up_pool(self):
        """Main level-up pool inspired by Vampire Survivors structure."""
        choices = []

        # ===== WEAPON UNLOCKS =====
        if self.weapon_manager:
            weapon_unlocks = [
                ("Knife", "Throw fast knives forward", "projectile", lambda: self.weapon_manager.unlock_weapon("Knife"), (210, 210, 230), 'dps'),
                ("Fireball", "Heavy fire projectile", "fire", lambda: self.weapon_manager.unlock_weapon("Fireball"), (255, 110, 40), 'dps'),
                ("Ice Shard", "Rapid ice shard barrage", "ice", lambda: self.weapon_manager.unlock_weapon("Ice Shard"), (120, 210, 255), 'dps'),
                ("Lightning Orb", "Arc lightning through enemies", "lightning", lambda: self.weapon_manager.unlock_weapon("Lightning Orb"), (255, 255, 100), 'dps'),
                ("Axe", "Slow, heavy spinning axe", "damage", lambda: self.weapon_manager.unlock_weapon("Axe"), (180, 180, 200), 'tank'),
            ]
            for name, desc, icon, apply, color, build in weapon_unlocks:
                if not self.weapon_manager.has_weapon(name) and self._player_can_unlock_more_weapons():
                    choices.append(self._make_choice(name, desc, icon, apply, color, build))

            # ===== WEAPON LEVEL UPS =====
            for weapon in self.weapon_manager.get_upgradable_weapons():
                choices.append(
                    self._make_choice(
                        f"{weapon.name} Up",
                        f"Level {weapon.level} -> {weapon.level + 1}",
                        "projectile",
                        lambda weapon_name=weapon.name: self.weapon_manager.level_up_weapon(weapon_name),
                        (255, 215, 100),
                        'dps',
                    )
                )

        # ===== PASSIVE / CORE STATS =====
        choices.extend([
            self._make_choice("Spinach", "+15% weapon damage", "damage",
                              lambda: setattr(self.player, 'damage_multiplier', self.player.damage_multiplier * 1.15),
                              (255, 100, 100), 'dps'),
            self._make_choice("Wings", "+15% move speed", "speed",
                              lambda: setattr(self.player, 'speed', self.player.speed * 1.15),
                              (100, 255, 100), None),
            self._make_choice("Empty Tome", "+12% attack speed", "firespeed",
                              lambda: setattr(self.player, 'attack_speed_multiplier', self.player.attack_speed_multiplier * 1.12),
                              (255, 200, 50), 'dps'),
            self._make_choice("Candelabrador", "+1 projectile", "projectile",
                              lambda: setattr(self.player, 'projectile_count_bonus', self.player.projectile_count_bonus + 1),
                              (255, 180, 90), 'dps'),
            self._make_choice("Bracer", "+15% projectile speed", "projectile",
                              lambda: self._apply_projectile_speed(1.15),
                              (255, 255, 100), 'dps'),
            self._make_choice("Hollow Heart", "+30 max HP", "hp",
                              lambda: self._apply_max_hp_buff(30),
                              (255, 50, 50), 'tank'),
            self._make_choice("Pummarola", "Regen +1.5 HP/sec", "regen",
                              lambda: setattr(self.player, 'health_regen', getattr(self.player, 'health_regen', 0) + 1.5),
                              (50, 255, 50), 'tank'),
            self._make_choice("Attractorb", "+35 pickup range", "magnet",
                              lambda: setattr(self, 'xp_pickup_range', getattr(self, 'xp_pickup_range', 100) + 35),
                              (100, 255, 255), None),
            self._make_choice("Armor", "+8% damage reduction", "reduction",
                              lambda: setattr(self.player, 'damage_reduction', min(0.75, self.player.damage_reduction + 0.08)),
                              (150, 150, 255), 'tank'),
            self._make_choice("Shield Sigil", "+1s shield duration", "shield",
                              lambda: setattr(self.player, 'shield_duration', self.player.shield_duration + 1),
                              (100, 150, 255), 'tank'),
        ])

        return choices

    def generate_level_up_choices(self):
        """Generate 3 random level-up choices from a richer pool."""
        pool = self._get_level_up_pool()
        if len(pool) <= 3:
            self.level_up_choices = pool
        else:
            self.level_up_choices = random.sample(pool, 3)
        self.selected_choice = -1

    def generate_build_level_up_choices(self):
        """Generate stronger build-specialized choices once the build is established."""
        if self.player.build == 'dps':
            all_buffs = [
                self._make_choice("Duplicator", "+1 projectile", "projectile",
                                  lambda: setattr(self.player, 'projectile_count_bonus', self.player.projectile_count_bonus + 1),
                                  (255, 150, 100), 'dps'),
                self._make_choice("Critical Chance", "+8% crit chance", "crit",
                                  lambda: setattr(self.player, 'critical_chance', min(1.0, self.player.critical_chance + 0.08)),
                                  (255, 50, 255), 'dps'),
                self._make_choice("Critical Damage", "+25% crit damage", "crit",
                                  lambda: setattr(self.player, 'critical_damage', self.player.critical_damage + 0.25),
                                  (255, 120, 255), 'dps'),
                self._make_choice("Dual Shot", "Fire 2 projectiles", "dualshot",
                                  lambda: setattr(self.player, 'dual_shot', True),
                                  (255, 150, 50), 'dps'),
                self._make_choice("Triple Shot", "Fire 3 projectiles", "tripleshot",
                                  lambda: setattr(self.player, 'triple_shot', True),
                                  (255, 100, 255), 'dps'),
                self._make_choice("Piercing Shots", "Shots pierce enemies", "piercing",
                                  lambda: setattr(self.player, 'piercing', True),
                                  (200, 200, 255), 'dps'),
                self._make_choice("Fire Bullets", "Add burn to projectiles", "fire",
                                  lambda: self._apply_fire_bullets(),
                                  (255, 80, 20), 'dps'),
                self._make_choice("Ice Bullets", "Add strong slow", "ice",
                                  lambda: setattr(self.player, 'ice_bullets', True),
                                  (100, 200, 255), 'dps'),
                self._make_choice("Lightning Arc", "Chain to more enemies", "lightning",
                                  lambda: self._apply_lightning(),
                                  (255, 255, 100), 'dps'),
                self._make_choice("Split Shot", "Projectiles split on kill", "split",
                                  lambda: setattr(self.player, 'split_shot', True),
                                  (200, 100, 255), 'dps'),
            ]
        else:
            all_buffs = [
                self._make_choice("Fortified Heart", "+60 max HP", "hp",
                                  lambda: self._apply_max_hp_buff(60),
                                  (255, 50, 50), 'tank'),
                self._make_choice("Armor Plating", "+10% damage reduction", "reduction",
                                  lambda: setattr(self.player, 'damage_reduction', min(0.8, self.player.damage_reduction + 0.10)),
                                  (150, 150, 255), 'tank'),
                self._make_choice("Guardian Aura", "+25 aura radius and +8 DPS", "aura",
                                  lambda: self._apply_aura_damage_buff(),
                                  (255, 150, 50), 'tank'),
                self._make_choice("Shield Regen", "Shield cooldown recovers faster", "shieldregen",
                                  lambda: self._apply_shield_regen(),
                                  (100, 200, 255), 'tank'),
                self._make_choice("Shockwave", "Taking hit blasts enemies back", "shockwave",
                                  lambda: self._apply_shockwave(),
                                  (255, 255, 100), 'tank'),
                self._make_choice("Standing Armor", "Standing still grants +15% DR", "standing",
                                  lambda: setattr(self.player, 'standing_still_bonus', self.player.standing_still_bonus + 0.15),
                                  (100, 255, 100), 'tank'),
            ]

        if len(all_buffs) <= 3:
            self.level_up_choices = all_buffs
        else:
            self.level_up_choices = random.sample(all_buffs, 3)
        self.selected_choice = -1
    
    def _apply_max_hp_buff(self, amount):
        """Increase max HP and heal."""
        self.player.max_health += amount
        self.player.health = min(self.player.health + amount, self.player.max_health)

    def _apply_projectile_speed(self, multiplier):
        """Increase projectile speed."""
        for weapon in self.weapon_manager.weapons:
            weapon.projectile_speed *= multiplier
    
    def _apply_fire_bullets(self):
        """Apply fire bullets buff."""
        self.player.fire_bullets = True
        self.player.fire_damage += 8
    
    def _apply_lightning(self):
        """Apply lightning bullets."""
        self.player.lightning_bullets = True
        self.player.chain_count += 1
        self.player.chain_range += 20
    
    def _apply_aura_damage_buff(self):
        """Apply aura damage buff."""
        self.player.aura_radius += 25
        self.player.aura_damage += 8
    
    def _apply_shield_regen(self):
        """Apply shield regeneration."""
        self.player.shield_duration += 1
        self.player.shield_cooldown = max(2.5, self.player.shield_cooldown - 1.0)
    
    def _apply_shockwave(self):
        """Apply shockwave on hit."""
        self.player.shockwave_on_hit = True
        self.player.shockwave_damage += 12
        self.player.shockwave_radius += 10
    
    def select_buff(self, index):
        """Select and apply a buff."""
        if 0 <= index < len(self.level_up_choices):
            buff = self.level_up_choices[index]
            buff["apply"]()
            
            # Add build tendency
            if "build" in buff and buff["build"]:
                self.player.add_build_tendency(buff["build"])
            
            self.game_state = 'playing'
            self.level_up_choices = []
            self.selected_choice = -1
    
    def start_game(self):
        """Start a new game."""
        world_width = 2400
        world_height = 2400
        self.player = Player(world_width // 2, world_height // 2)

        # Apply selected character stats
        if self.character_manager.selected_character:
            self.character_manager.selected_character.apply_stats(self.player)
            # Set starting weapon based on character
            char = self.character_manager.selected_character
            self.weapon_manager = WeaponManager(self.player)
            # Reset to starting weapon
            self.weapon_manager.weapons.clear()
            self.weapon_manager.projectiles.clear()
            self.weapon_manager.add_weapon(
                self.weapon_manager.weapon_factories[char.starting_weapon]()
            )
        else:
            self.weapon_manager = WeaponManager(self.player)

        # Apply permanent PowerUps
        self.powerup_manager.apply_all_powerups(self.player)

        # Abilities are already set from selection screen, just update player reference
        if self.ability_system:
            self.ability_system.player = self.player
        
        # Apply pending abilities from selection screen
        if hasattr(self, '_pending_abilities') and self._pending_abilities:
            for slot_idx, ability_name in enumerate(self._pending_abilities):
                if slot_idx < 2:  # Max 2 slots
                    for ab in self.ability_system.all_abilities:
                        if ab.name == ability_name:
                            self.ability_system.selected_abilities[slot_idx] = ab
                            break
            # Clear pending
            del self._pending_abilities

        # Create enemy spawner with stage manager
        self.enemy_spawner = EnemySpawner(
            self.screen_width, self.screen_height,
            stage_manager=self.stage_manager
        )
        self.enemies = []
        self.dying_enemies = []
        self.xp_orbs = []
        self.hit_effects = []
        self.score = 0
        self.survival_time = 0
        self.kill_count = 0
        self.camera_offset = [0, 0]
        self.game_state = 'playing'
        self.play_stage_music()  # Play stage music when starting game
        self.owned_passives = []
        self.enemies_frozen = False
        self.freeze_timer = 0
        self.boss_alive = False
        self.boss_defeated_this_run = False

        # Reset systems
        self.evolution_system = EvolutionSystem()
        self.boss_spawner = BossSpawner(self.screen_width, self.screen_height, self.stage_manager)
        self.chest_manager = ChestManager()
        self.damage_numbers = DamageNumberManager()
        self.stage_items = StageItemManager()

        self.input_manager.reset()
        if hasattr(self, 'xp_pickup_range'):
            delattr(self, 'xp_pickup_range')
    
    def play_menu_music(self):
        """Play background music for main menu."""
        if not self.menu_music_playing and os.path.exists(self.menu_music_path):
            try:
                pygame.mixer.music.load(self.menu_music_path)
                pygame.mixer.music.play(-1)  # -1 means loop indefinitely
                self.menu_music_playing = True
            except Exception as e:
                pass  # Silently fail if music can't be loaded
    
    def stop_menu_music(self):
        """Stop background music."""
        if self.menu_music_playing:
            pygame.mixer.music.stop()
            self.menu_music_playing = False
    
    def play_stage_music(self):
        """Play background music for stage."""
        self.stop_menu_music()  # Stop menu music if playing
        if not self.stage_music_playing and os.path.exists(self.stage_music_path):
            try:
                pygame.mixer.music.load(self.stage_music_path)
                pygame.mixer.music.play(-1)  # -1 means loop indefinitely
                self.stage_music_playing = True
            except Exception as e:
                pass  # Silently fail if music can't be loaded
    
    def stop_stage_music(self):
        """Stop stage background music."""
        if self.stage_music_playing:
            pygame.mixer.music.stop()
            self.stage_music_playing = False
        
    def restart(self):
        """Restart the game."""
        self.start_game()
        self.game_state = 'playing'
    
    def reset_game_state(self):
        """Reset game state when returning to menu."""
        self.stop_stage_music()  # Stop stage music when returning to menu
        
        # Clear all game entities and state
        self.enemies = []
        self.dying_enemies = []
        self.xp_orbs = []
        self.hit_effects = []
        self.shadow_clones = []
        
        # Reset timers and counters
        self.survival_time = 0
        self.kill_count = 0
        self.score = 0
        self.clone_timer = 0
        self.boss_alive = False
        self.boss_defeated_this_run = False
        self.enemies_frozen = False
        self.freeze_timer = 0
        
        # Reset systems
        self.boss_spawner = BossSpawner(self.screen_width, self.screen_height, self.stage_manager)
        
        # Reset stage manager state
        self.stage_manager.current_stage = None
        self.stage_manager.selected_stage = "Mad Forest"  # Reset to default
        
        # Reset selected abilities for next stage select
        self.selected_ability_indices = []
        
        # Clear pending abilities
        if hasattr(self, '_pending_abilities'):
            del self._pending_abilities
        
        # Clear player reference if exists
        self.player = None
        self.weapon_manager = None
        self.enemy_spawner = None
        
    def cleanup(self):
        """Clean up resources."""
        self.stop_menu_music()
        self.stop_stage_music()
        self.hand_detector.release()
        self.cap.release()
        pygame.quit()
    
    def draw(self):
        """Draw everything."""
        self.screen.fill((30, 30, 50))

        if self.game_state == 'menu':
            self.play_menu_music()  # Play menu background music
            self.menu_button_rect = self.renderer.draw_main_menu({'dt': self.dt})
            pygame.display.flip()
            return

        if self.game_state == 'stage_select':
            self.stage_select_rects, self.back_to_menu_rect = self.renderer.draw_stage_select_screen(
                self.stage_manager.get_stage_list()
            )
            pygame.display.flip()
            return

        if self.game_state == 'ability_select':
            self.ability_card_rects, self.ability_confirm_rect, self.ability_back_rect = self.renderer.draw_ability_select_screen(
                self.available_abilities, self.selected_ability_indices
            )
            pygame.display.flip()
            return

        # Draw game world
        game_objects = {
            'camera_x': -int(self.camera_offset[0]),
            'camera_y': -int(self.camera_offset[1]),
            'xp_orbs': self.xp_orbs,
            'enemies': self.enemies,
            'dying_enemies': self.dying_enemies,
            'player': self.player,
            'projectiles': self.weapon_manager.projectiles if self.weapon_manager else [],
            'hit_effects': self.hit_effects,
            'shadow_clones': self.shadow_clones,
        }
        self.renderer.draw_game_world(game_objects, stage=self.stage_manager.current_stage)

        # Draw stage items
        self.stage_items.draw(self.screen, (-int(self.camera_offset[0]), -int(self.camera_offset[1])))

        # Draw treasure chests
        self.chest_manager.draw(self.screen, (-int(self.camera_offset[0]), -int(self.camera_offset[1])))

        # Draw damage numbers
        self.damage_numbers.draw(self.screen, (-int(self.camera_offset[0]), -int(self.camera_offset[1])))

        # Draw abilities HUD (top center)
        self.renderer.draw_ability_hud(self.screen, self.ability_system)

        # Draw UI with new stats
        gesture_text = f"Gesture: {self.input_manager.gesture_data['gesture']}"
        # Only show boss timer if boss hasn't spawned yet
        boss_timer_value = 0 if self.boss_alive else (self.boss_spawner.get_next_boss_time(self.survival_time) if self.boss_spawner else 0)

        self.renderer.draw_ui(
            self.player, self.score, self.survival_time,
            self.enemy_spawner.current_difficulty if self.enemy_spawner else 1,
            gesture_text, self.show_camera, self.camera_frame, self.camera_preview_rect,
            extra_info={
                'kill_count': self.kill_count,
                'boss_timer': boss_timer_value,
                'enemies_frozen': self.enemies_frozen,
                'boss_alive': self.boss_alive,
            }
        )

        # Draw Skip Boss button when boss is alive - DISABLED TEMPORARILY
        # if self.boss_alive:
        #     self.skip_boss_rect = self.renderer.draw_skip_boss_button(self.screen)
        # elif not self.boss_defeated_this_run and self.survival_time < 290:
        #     # Draw Skip to Boss button (only before boss spawns)
        #     self.skip_to_boss_rect = self.renderer.draw_skip_to_boss_button(self.screen)
        # else:
        #     self.skip_to_boss_rect = None

        # Draw overlays
        if self.game_state == 'paused':
            self.pause_rects = self.renderer.draw_pause_screen()
        elif self.game_state == 'game_over':
            # Save PowerUp progress
            self.powerup_manager.save_progress()
            self.renderer.draw_game_over_screen(self.score, self.survival_time, self.player.level)
        elif self.game_state == 'stage_clear':
            self.stage_clear_rects = self.renderer.draw_stage_clear_screen(
                self.score, self.survival_time, self.kill_count, self.player.level
            )
        elif self.game_state == 'level_up':
            # Check for Arcana selection opportunity
            if hasattr(self, 'arcana_selection') and self.arcana_selection:
                self.level_up_rects = self.renderer.draw_arcana_screen(
                    self.player, self.arcana_manager.get_random_choices(3)
                )
            else:
                self.level_up_rects = self.renderer.draw_level_up_screen(self.player, self.level_up_choices)

        pygame.display.flip()
