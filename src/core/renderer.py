"""
Renderer - Handles all drawing/rendering functions.
"""

import pygame
import cv2
import numpy as np
import math
import os


class Renderer:
    """
    Manages all screen drawing and rendering.
    """
    
    def __init__(self, screen, screen_width, screen_height):
        self.screen = screen
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.current_stage = None  # For stage-based background colors

        # Fonts
        self.font = pygame.font.Font(None, 36)
        self.large_font = pygame.font.Font(None, 72)
        self.xlarge_font = pygame.font.Font(None, 96)

        # Menu animation
        self.menu_animation_timer = 0
        self.title_y_offset = 0

        # Load XP orb sprite
        self.xp_orb_sprite = self._load_xp_orb_sprite()

        # Load menu background image
        self.menu_background = self._load_menu_background()

        # Load floor textures
        self.floor_textures = self._load_floor_textures()

    def _load_xp_orb_sprite(self):
        """Load XP orb sprite."""
        try:
            sprite_path = os.path.join("sprites", "xp_orb.png")
            if os.path.exists(sprite_path):
                return pygame.image.load(sprite_path).convert_alpha()
        except Exception:
            pass
        return None

    def _load_menu_background(self):
        """Load menu background image."""
        try:
            bg_path = os.path.join("sprites", "background_menu.png")
            if os.path.exists(bg_path):
                bg_image = pygame.image.load(bg_path).convert()
                # Scale to fit screen
                bg_image = pygame.transform.scale(bg_image, (self.screen_width, self.screen_height))
                return bg_image
        except Exception:
            pass
        return None

    def _load_floor_textures(self):
        """Load all floor textures from the sprites/floor directory."""
        textures = {}
        floor_dir = os.path.join("sprites", "floor")
        
        # Ensure directory exists
        if not os.path.exists(floor_dir):
            try:
                os.makedirs(floor_dir)
            except: pass

        # Map stage names to filenames
        stage_files = {
            "Mad Forest": "bestiary-Mad_Forest.png",
            "Inlaid Library": "library_floor.png",
            "Dairy Plant": "factory_floor.png",
            "Gallo Tower": "tower_floor.png",
            "Bone Zone": "bone_floor.png"
        }

        for stage_name, filename in stage_files.items():
            path = os.path.join(floor_dir, filename)
            if os.path.exists(path):
                textures[stage_name] = pygame.image.load(path).convert()
        
        return textures
    
    def _draw_procedural_background(self):
        """Draw procedural background as fallback."""
        # Dark gradient sky
        for y in range(self.screen_height):
            if y < self.screen_height // 2:
                # Sky gradient (dark red to black)
                color_ratio = y / (self.screen_height // 2)
                r = int(40 * (1 - color_ratio))
                g = int(10 * (1 - color_ratio))
                b = int(20 * (1 - color_ratio))
            else:
                # Ground gradient (dark brown to black)
                color_ratio = (y - self.screen_height // 2) / (self.screen_height // 2)
                r = int(30 * (1 - color_ratio * 0.5))
                g = int(20 * (1 - color_ratio * 0.5))
                b = int(15 * (1 - color_ratio * 0.5))
            pygame.draw.line(self.screen, (r, g, b), (0, y), (self.screen_width, y))

        # Pixel art castle silhouette in background
        self._draw_castle_silhouette()

        # Animated bats flying
        self._draw_menu_bats()

        # Floating ember particles
        self._draw_menu_embers()

        # Moon
        self._draw_menu_moon()
    
    def draw_main_menu(self, game_state):
        """Draw the main menu screen with background image."""
        dt = game_state.get('dt', 0)

        # Update animation
        self.menu_animation_timer += dt

        # ===== DRAW BACKGROUND IMAGE =====
        if self.menu_background:
            self.screen.blit(self.menu_background, (0, 0))
            # Add animated overlay elements for ambiance
            self._draw_menu_embers()
            self._draw_menu_bats()
        else:
            # Fallback to procedural background if image not found
            self._draw_procedural_background()

        # ===== PIXEL ART TITLE =====
        title_y = 140
        
        # Title with glowing animation
        glow_intensity = int(0.5 + 0.5 * np.sin(self.menu_animation_timer * 3))
        
        # Shadow layers for pixel effect
        for offset in [(4, 4), (2, 2)]:
            shadow_text = self.xlarge_font.render("VAMPIRE SURVIVORS", True, (0, 0, 0))
            shadow_rect = shadow_text.get_rect(center=(self.screen_width//2 + offset[0], title_y + 35 + offset[1]))
            self.screen.blit(shadow_text, shadow_rect)
        
        # Main title - VAMPIRE SURVIVORS (red)
        title_text = self.xlarge_font.render("VAMPIRE SURVIVORS", True, (220, 50, 50))
        title_rect = title_text.get_rect(center=(self.screen_width//2, title_y + 35))
        self.screen.blit(title_text, title_rect)
        
        # Red glow
        if glow_intensity > 0.5:
            glow_surf = pygame.Surface((self.screen_width, 80), pygame.SRCALPHA)
            glow_color = (220, 50, 50, int(30 * glow_intensity))
            pygame.draw.rect(glow_surf, glow_color, (self.screen_width//2 - 350, title_y + 25, 700, 80), border_radius=10)
            self.screen.blit(glow_surf, (0, 0))

        # Animated subtitle with typing effect
        subtitle_text = "Destroy the Vampire Horde"
        typing_progress = int((np.sin(self.menu_animation_timer * 0.5) + 1) / 2 * len(subtitle_text))
        typed_text = subtitle_text[:typing_progress]
        if typed_text:
            subtitle = self.font.render(typed_text, True, (200, 180, 160))
            sub_rect = subtitle.get_rect(center=(self.screen_width//2, title_y + 130))
            self.screen.blit(subtitle, sub_rect)
            
            # Cursor blink
            if int(self.menu_animation_timer * 2) % 2 == 0:
                cursor_x = sub_rect.x + len(typed_text) * 20
                pygame.draw.line(self.screen, (200, 180, 160), (cursor_x, title_y + 120), (cursor_x, title_y + 140), 2)

        # Control hints (without emojis - Pygame doesn't support emoji fonts well)
        small_font = pygame.font.Font(None, 24)
        controls = [
            "Hand - Move  |  Finger - Aim  |  Fist - Shield  |  Peace - Pause",
            "P: Pause  |  C: Camera  |  ESC: Quit  |  R: Restart"
        ]
        
        for i, line in enumerate(controls):
            alpha = int(max(0, min(255, 180 + 40 * np.sin(self.menu_animation_timer * 2 + i))))
            info_text = small_font.render(line, True, (alpha, alpha, min(255, alpha + 40)))
            info_rect = info_text.get_rect(center=(self.screen_width//2, 420 + i * 30))
            self.screen.blit(info_text, info_rect)

        # ===== PIXEL ART START BUTTON =====
        button_rect = pygame.Rect(self.screen_width // 2 - 120, 490, 240, 70)
        mouse_pos = pygame.mouse.get_pos()
        button_hover = button_rect.collidepoint(mouse_pos)
        
        # Button shadow
        shadow_color = (40, 30, 20)
        pygame.draw.rect(self.screen, shadow_color, button_rect.move(4, 4), border_radius=8)
        
        # Button background with pixel art style
        if button_hover:
            # Animated glow on hover
            glow_size = int(5 + 3 * np.sin(self.menu_animation_timer * 5))
            glow_surf = pygame.Surface((button_rect.width + glow_size * 2, button_rect.height + glow_size * 2), pygame.SRCALPHA)
            pygame.draw.rect(glow_surf, (255, 215, 100, 80), (0, 0, glow_surf.get_width(), glow_surf.get_height()), border_radius=12)
            self.screen.blit(glow_surf, (button_rect.x - glow_size, button_rect.y - glow_size))
            
            btn_color = (180, 120, 50)
        else:
            btn_color = (120, 80, 30)
        
        # Main button
        pygame.draw.rect(self.screen, btn_color, button_rect, border_radius=8)
        
        # Pixel art border
        border_color = (255, 215, 100) if button_hover else (180, 150, 100)
        pygame.draw.rect(self.screen, border_color, button_rect, 3, border_radius=8)
        
        # Inner highlight
        inner_rect = pygame.Rect(button_rect.x + 4, button_rect.y + 4, button_rect.width - 8, button_rect.height // 2 - 4)
        highlight_r = min(255, btn_color[0] + 30)
        highlight_g = min(255, btn_color[1] + 30)
        highlight_b = min(255, btn_color[2] + 30)
        pygame.draw.rect(self.screen, (highlight_r, highlight_g, highlight_b), inner_rect, border_radius=6)
        
        # START text with pixel effect
        start_text = self.large_font.render("START", True, (255, 255, 255))
        text_rect = start_text.get_rect(center=button_rect.center)
        
        # Text shadow
        shadow_surf = pygame.Surface((start_text.get_width(), start_text.get_height()), pygame.SRCALPHA)
        shadow_text = self.large_font.render("START", True, (0, 0, 0))
        shadow_rect = shadow_text.get_rect(center=(button_rect.center[0] + 2, button_rect.center[1] + 2))
        self.screen.blit(shadow_text, shadow_rect)
        self.screen.blit(start_text, text_rect)
        
        # Pulsing "Select Stage" text
        enter_alpha = int(180 + 60 * np.sin(self.menu_animation_timer * 3))
        enter_text = small_font.render("Click to select stage", True, (enter_alpha, enter_alpha, enter_alpha))
        enter_rect = enter_text.get_rect(center=(self.screen_width//2, 580))
        self.screen.blit(enter_text, enter_rect)

        # Version and credits
        version_text = small_font.render("v1.0 - Holy Knight Edition", True, (80, 70, 60))
        version_rect = version_text.get_rect(center=(self.screen_width//2, self.screen_height - 40))
        self.screen.blit(version_text, version_rect)
        
        credits_text = small_font.render("Computer Vision Course Project", True, (70, 60, 50))
        credits_rect = credits_text.get_rect(center=(self.screen_width//2, self.screen_height - 20))
        self.screen.blit(credits_text, credits_rect)

        return button_rect
    
    def _draw_castle_silhouette(self):
        """Draw pixel art castle silhouette in background."""
        castle_color = (25, 20, 30)
        base_y = self.screen_height // 2 + 50
        
        # Main castle body
        pygame.draw.rect(self.screen, castle_color, (self.screen_width//2 - 150, base_y - 100, 300, 150))
        
        # Towers
        pygame.draw.rect(self.screen, castle_color, (self.screen_width//2 - 180, base_y - 150, 60, 200))
        pygame.draw.rect(self.screen, castle_color, (self.screen_width//2 + 120, base_y - 150, 60, 200))
        pygame.draw.rect(self.screen, castle_color, (self.screen_width//2 - 30, base_y - 180, 60, 230))
        
        # Tower tops (crenellations)
        for x in range(self.screen_width//2 - 180, self.screen_width//2 - 120, 15):
            pygame.draw.rect(self.screen, castle_color, (x, base_y - 160, 8, 10))
        for x in range(self.screen_width//2 + 120, self.screen_width//2 + 180, 15):
            pygame.draw.rect(self.screen, castle_color, (x, base_y - 160, 8, 10))
        for x in range(self.screen_width//2 - 30, self.screen_width//2 + 30, 15):
            pygame.draw.rect(self.screen, castle_color, (x, base_y - 190, 8, 10))
        
        # Windows (glowing)
        window_glow = int(max(100, 150 + 50 * np.sin(self.menu_animation_timer * 2)))
        window_color = (window_glow, max(50, window_glow // 2), 50)
        pygame.draw.rect(self.screen, window_color, (self.screen_width//2 - 165, base_y - 80, 15, 20))
        pygame.draw.rect(self.screen, window_color, (self.screen_width//2 + 135, base_y - 80, 15, 20))
        pygame.draw.rect(self.screen, window_color, (self.screen_width//2 - 10, base_y - 120, 20, 25))
        
        # Ground
        pygame.draw.rect(self.screen, (20, 15, 25), (0, base_y + 50, self.screen_width, self.screen_height))
    
    def _draw_menu_bats(self):
        """Draw animated bats flying across screen."""
        num_bats = 3
        for i in range(num_bats):
            # Calculate bat position with circular motion
            angle = self.menu_animation_timer * 0.5 + i * (2 * np.pi / num_bats)
            x = int(self.screen_width * 0.2 + self.screen_width * 0.3 * np.cos(angle))
            y = int(100 + 80 * np.sin(angle * 1.5) + i * 40)
            
            # Bat size
            size = 8
            
            # Draw pixel bat
            bat_color = (40, 30, 50)
            # Body
            pygame.draw.rect(self.screen, bat_color, (x - size//2, y - size//4, size, size//2))
            # Wings
            wing_offset = int(3 * np.sin(self.menu_animation_timer * 8 + i))
            pygame.draw.polygon(self.screen, bat_color, [
                (x - size//2, y), (x - size, y - 5 + wing_offset), (x - size//2, y + size//4)
            ])
            pygame.draw.polygon(self.screen, bat_color, [
                (x + size//2, y), (x + size, y - 5 + wing_offset), (x + size//2, y + size//4)
            ])
            # Eyes
            pygame.draw.rect(self.screen, (200, 50, 50), (x - 3, y - 1, 2, 2))
            pygame.draw.rect(self.screen, (200, 50, 50), (x + 2, y - 1, 2, 2))
    
    def _draw_menu_embers(self):
        """Draw floating ember particles."""
        num_embers = 20
        for i in range(num_embers):
            # Calculate ember position
            seed = i * 137.5
            x = int((seed * 7.3 + self.menu_animation_timer * 20 * (1 + i % 3)) % self.screen_width)
            y = int(self.screen_height - ((seed * 3.1 + self.menu_animation_timer * 30 * (1 + i % 2)) % (self.screen_height + 100)))
            
            # Ember size and color
            size = max(1, 3 - i % 3)
            color_value = max(100, min(255, 255 - i * 10))
            ember_color = (color_value, color_value // 2, 20)
            
            # Draw pixel
            pygame.draw.rect(self.screen, ember_color, (x, y, size, size))
    
    def _draw_menu_moon(self):
        """Draw pixel art moon."""
        moon_x = self.screen_width - 150
        moon_y = 80
        moon_radius = 40
        
        # Moon glow
        for radius in range(moon_radius + 20, moon_radius, -5):
            alpha = int(50 * (1 - (radius - moon_radius) / 20))
            glow_surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (255, 255, 200, alpha), (radius, radius), radius)
            self.screen.blit(glow_surf, (moon_x - radius, moon_y - radius))
        
        # Moon body (pixel art circle)
        moon_color = (255, 255, 220)
        pygame.draw.circle(self.screen, moon_color, (moon_x, moon_y), moon_radius)
        
        # Crescent shadow
        pygame.draw.circle(self.screen, (20, 20, 40), (moon_x + 15, moon_y - 5), moon_radius - 5)
    
    def draw_level_up_screen(self, player, level_up_choices):
        """Draw level up screen with buff choices."""
        # Semi-transparent overlay
        overlay = pygame.Surface((self.screen_width, self.screen_height))
        overlay.set_alpha(220)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        # Animated glow effect
        glow_alpha = int(120 + 40 * np.sin(pygame.time.get_ticks() / 200))
        glow_surf = pygame.Surface((self.screen_width, 60), pygame.SRCALPHA)
        pygame.draw.rect(glow_surf, (255, 255, 100, glow_alpha), (0, 0, self.screen_width, 60))
        self.screen.blit(glow_surf, (0, 40))
        
        # Level up title
        title_text = self.xlarge_font.render("LEVEL UP!", True, (255, 255, 150))
        title_rect = title_text.get_rect(center=(self.screen_width//2, 80))
        self.screen.blit(title_text, title_rect)
        
        level_text = self.large_font.render(f"Level {player.level}", True, (255, 255, 255))
        level_rect = level_text.get_rect(center=(self.screen_width//2, 150))
        self.screen.blit(level_text, level_rect)
        
        # Buff choices
        card_width = 260
        card_height = 320
        card_gap = 40
        total_width = card_width * 3 + card_gap * 2
        start_x = (self.screen_width - total_width) // 2
        card_y = 200
        
        card_rects = []
        
        for i, buff in enumerate(level_up_choices):
            card_x = start_x + i * (card_width + card_gap)
            card_rect = pygame.Rect(card_x, card_y, card_width, card_height)
            card_rects.append(card_rect)
            
            # Check hover
            mouse_pos = pygame.mouse.get_pos()
            is_hover = card_rect.collidepoint(mouse_pos)
            
            # Card background with gradient effect
            for y_offset in range(card_height):
                color = tuple(min(255, c + 30) for c in buff["color"]) if is_hover else buff["color"]
                color = tuple(max(0, c - 50) for c in color)
                pygame.draw.line(self.screen, color, (card_x, card_y + y_offset), (card_x + card_width, card_y + y_offset))
            
            # Card border glow
            border_color = (255, 255, 200) if is_hover else (150, 150, 150)
            border_width = 4 if is_hover else 2
            pygame.draw.rect(self.screen, border_color, card_rect, border_width, border_radius=15)
            
            # Glow effect around card
            if is_hover:
                glow_rect = pygame.Surface((card_width + 20, card_height + 20), pygame.SRCALPHA)
                pygame.draw.rect(glow_rect, (*buff["color"], 40), (0, 0, card_width + 20, card_height + 20), border_radius=20)
                self.screen.blit(glow_rect, (card_x - 10, card_y - 10))
            
            # Draw buff icon
            self.draw_buff_icon(self.screen, card_rect.centerx, card_y + 70, buff["name"], 75)
            
            # Card number badge
            badge_surf = pygame.Surface((30, 30), pygame.SRCALPHA)
            pygame.draw.circle(badge_surf, (255, 255, 255), (15, 15), 15)
            pygame.draw.circle(badge_surf, (50, 50, 50), (15, 15), 13)
            badge_text = pygame.font.Font(None, 24).render(f"{i+1}", True, (255, 255, 255))
            badge_rect = badge_text.get_rect(center=(15, 15))
            badge_surf.blit(badge_text, badge_rect)
            self.screen.blit(badge_surf, (card_x + 15, card_y + 15))
            
            # Buff name
            name_text = self.font.render(buff["name"], True, (255, 255, 255))
            name_rect = name_text.get_rect(center=(card_rect.centerx, card_y + 150))
            self.screen.blit(name_text, name_rect)
            
            # Buff description
            desc_text = self.font.render(buff["description"], True, (220, 220, 220))
            desc_rect = desc_text.get_rect(center=(card_rect.centerx, card_y + 190))
            self.screen.blit(desc_text, desc_rect)
            
            # Decorative line
            pygame.draw.line(self.screen, (100, 100, 100), (card_x + 30, card_y + 220), (card_x + card_width - 30, card_y + 220), 2)
            
            # Selection hint
            hint_text = pygame.font.Font(None, 24).render("CLICK or press [1/2/3]", True, (150, 150, 150))
            hint_rect = hint_text.get_rect(center=(card_rect.centerx, card_y + 275))
            self.screen.blit(hint_text, hint_rect)
        
        # Bottom instruction
        instruct_surf = pygame.Surface((self.screen_width, 40), pygame.SRCALPHA)
        pygame.draw.rect(instruct_surf, (0, 0, 0, 150), (0, 0, self.screen_width, 40))
        self.screen.blit(instruct_surf, (0, self.screen_height - 50))
        
        hint = self.font.render("Choose your upgrade!", True, (255, 255, 200))
        hint_rect = hint.get_rect(center=(self.screen_width//2, self.screen_height - 40))
        self.screen.blit(hint, hint_rect)
        
        return card_rects
    
    def draw_pause_screen(self):
        """Draw pause overlay with Resume and Quit buttons."""
        overlay = pygame.Surface((self.screen_width, self.screen_height))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        # Title
        pause_text = self.large_font.render("PAUSED", True, (255, 255, 255))
        text_rect = pause_text.get_rect(center=(self.screen_width//2, self.screen_height//2 - 100))
        self.screen.blit(pause_text, text_rect)
        
        # Button settings
        button_width = 250
        button_height = 60
        button_gap = 30
        start_y = self.screen_height // 2 - 20
        
        mouse_pos = pygame.mouse.get_pos()
        
        # Resume button
        resume_rect = pygame.Rect(self.screen_width//2 - button_width//2, start_y, button_width, button_height)
        resume_hover = resume_rect.collidepoint(mouse_pos)
        
        # Resume button styling
        resume_color = (100, 200, 100) if resume_hover else (50, 150, 50)
        pygame.draw.rect(self.screen, resume_color, resume_rect, border_radius=10)
        pygame.draw.rect(self.screen, (200, 255, 200), resume_rect, 3, border_radius=10)
        
        resume_text = self.font.render("Resume", True, (255, 255, 255))
        resume_text_rect = resume_text.get_rect(center=resume_rect.center)
        self.screen.blit(resume_text, resume_text_rect)
        
        # Quit button
        quit_rect = pygame.Rect(self.screen_width//2 - button_width//2, start_y + button_height + button_gap, button_width, button_height)
        quit_hover = quit_rect.collidepoint(mouse_pos)
        
        # Quit button styling
        quit_color = (200, 100, 100) if quit_hover else (150, 50, 50)
        pygame.draw.rect(self.screen, quit_color, quit_rect, border_radius=10)
        pygame.draw.rect(self.screen, (255, 200, 200), quit_rect, 3, border_radius=10)
        
        quit_text = self.font.render("Quit to Menu", True, (255, 255, 255))
        quit_text_rect = quit_text.get_rect(center=quit_rect.center)
        self.screen.blit(quit_text, quit_text_rect)
        
        # Instructions
        instruction_text = pygame.font.Font(None, 24).render("Press P to resume or ESC to quit", True, (180, 180, 180))
        inst_rect = instruction_text.get_rect(center=(self.screen_width//2, start_y + button_height * 2 + button_gap * 2 + 20))
        self.screen.blit(instruction_text, inst_rect)
        
        return resume_rect, quit_rect
    
    def draw_game_over_screen(self, score, survival_time, player_level):
        """Draw game over overlay."""
        overlay = pygame.Surface((self.screen_width, self.screen_height))
        overlay.set_alpha(150)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        game_over_text = self.large_font.render("GAME OVER", True, (255, 0, 0))
        go_rect = game_over_text.get_rect(center=(self.screen_width//2, self.screen_height//2 - 50))
        self.screen.blit(game_over_text, go_rect)
        
        stats = [
            f"Score: {score}",
            f"Survival Time: {int(survival_time)}s",
            f"Level: {player_level}"
        ]
        
        for i, stat in enumerate(stats):
            stat_text = self.font.render(stat, True, (255, 255, 255))
            stat_rect = stat_text.get_rect(center=(self.screen_width//2, self.screen_height//2 + 20 + i * 40))
            self.screen.blit(stat_text, stat_rect)
        
        restart_text = self.font.render("Press R to restart", True, (200, 200, 200))
        restart_rect = restart_text.get_rect(center=(self.screen_width//2, self.screen_height//2 + 150))
        self.screen.blit(restart_text, restart_rect)
    
    def draw_game_world(self, game_objects, stage=None):
        """
        Draw all game world objects (enemies, player, projectiles, effects).
        """
        camera_x = game_objects.get('camera_x', 0)
        camera_y = game_objects.get('camera_y', 0)

        # Draw grid with stage colors
        self.draw_grid(camera_x, camera_y, stage=stage)
        
        # Draw XP orbs
        for orb in game_objects.get('xp_orbs', []):
            screen_x = int(orb['x']) + camera_x
            screen_y = int(orb['y']) + camera_y
            if -50 < screen_x < self.screen_width + 50 and -50 < screen_y < self.screen_height + 50:
                # Use sprite if available, otherwise fallback to circle
                if self.xp_orb_sprite:
                    orb_size = orb['radius'] * 2  # Scale up for visibility
                    orb_sprite_scaled = pygame.transform.scale(self.xp_orb_sprite, (orb_size, orb_size))
                    self.screen.blit(orb_sprite_scaled, (screen_x - orb_size//2, screen_y - orb_size//2))
                else:
                    pygame.draw.circle(self.screen, (100, 255, 100), (screen_x, screen_y), orb['radius'])
                    pygame.draw.circle(self.screen, (150, 255, 150), (screen_x, screen_y), orb['radius'] + 3, 1)
        
        # Draw enemies
        for enemy in game_objects.get('enemies', []):
            screen_x = int(enemy.x) + camera_x
            screen_y = int(enemy.y) + camera_y
            if -100 < screen_x < self.screen_width + 100 and -100 < screen_y < self.screen_height + 100:
                orig_x, orig_y = enemy.x, enemy.y
                enemy.x, enemy.y = screen_x, screen_y
                enemy.draw(self.screen)
                enemy.x, enemy.y = orig_x, orig_y
        
        # Draw dying enemies (red flash + fade out)
        for enemy in game_objects.get('dying_enemies', []):
            screen_x = int(enemy.x) + camera_x
            screen_y = int(enemy.y) + camera_y
            if -100 < screen_x < self.screen_width + 100 and -100 < screen_y < self.screen_height + 100:
                # Calculate alpha based on remaining death timer (0.4s total)
                alpha = int((enemy.death_timer / 0.4) * 200)
                
                # Flash red then fade
                if enemy.death_timer > 0.2:
                    # First half: bright red flash
                    flash_color = (255, 60, 60)
                else:
                    # Second half: fade to original color
                    orig_color = getattr(enemy, 'original_color', enemy.color)
                    fade_ratio = enemy.death_timer / 0.2
                    flash_color = tuple(max(0, min(255, int(orig_color[i] * fade_ratio + 255 * (1 - fade_ratio)))) for i in range(3))
                
                # Draw red overlay on top of enemy
                orig_x, orig_y = enemy.x, enemy.y
                enemy.x, enemy.y = screen_x, screen_y
                enemy.draw(self.screen)
                
                # Red flash overlay
                overlay = pygame.Surface((enemy.radius * 2 + 4, enemy.radius * 2 + 4), pygame.SRCALPHA)
                pygame.draw.circle(overlay, (*flash_color, alpha), (enemy.radius + 2, enemy.radius + 2), enemy.radius + 2)
                self.screen.blit(overlay, (screen_x - enemy.radius - 2, screen_y - enemy.radius - 2))
                
                enemy.x, enemy.y = orig_x, orig_y
        
        # Draw player
        player = game_objects.get('player')
        if player:
            player_screen_x = int(player.x) + camera_x
            player_screen_y = int(player.y) + camera_y
            orig_px, orig_py = player.x, player.y
            player.x, player.y = player_screen_x, player_screen_y
            player.draw(self.screen)
            player.x, player.y = orig_px, orig_py

        # Draw shadow clones (semi-transparent player copies)
        for clone in game_objects.get('shadow_clones', []):
            screen_x = int(clone['x']) + camera_x
            screen_y = int(clone['y']) + camera_y

            # Clone visual - semi-transparent ninja-like figure
            clone_surf = pygame.Surface((40, 50), pygame.SRCALPHA)

            # Body (translucent blue)
            body_color = (100, 200, 255, clone['alpha'])
            pygame.draw.rect(clone_surf, body_color, (10, 15, 20, 25), border_radius=3)

            # Head
            pygame.draw.circle(clone_surf, body_color, (20, 10), 8)

            # Headband (Naruto style)
            pygame.draw.rect(clone_surf, (50, 50, 50, clone['alpha']), (12, 8, 16, 3))
            pygame.draw.rect(clone_surf, (200, 200, 200, clone['alpha']), (18, 8, 4, 3))

            # Eyes
            pygame.draw.rect(clone_surf, (255, 255, 255, clone['alpha']), (16, 10, 2, 2))
            pygame.draw.rect(clone_surf, (255, 255, 255, clone['alpha']), (22, 10, 2, 2))

            # Arms
            pygame.draw.rect(clone_surf, body_color, (5, 18, 6, 15))
            pygame.draw.rect(clone_surf, body_color, (29, 18, 6, 15))

            # Legs
            pygame.draw.rect(clone_surf, body_color, (12, 38, 6, 10))
            pygame.draw.rect(clone_surf, body_color, (22, 38, 6, 10))

            # Glow effect
            glow_surf = pygame.Surface((60, 60), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (100, 200, 255, 40), (30, 30), 25)
            self.screen.blit(glow_surf, (screen_x - 30, screen_y - 30))

            # Draw clone
            self.screen.blit(clone_surf, (screen_x - 20, screen_y - 25))
        
        # Draw projectiles
        for proj in game_objects.get('projectiles', []):
            screen_x = int(proj.x) + camera_x
            screen_y = int(proj.y) + camera_y
            orig_px, orig_py = proj.x, proj.y
            proj.x, proj.y = screen_x, screen_y
            proj.draw(self.screen)
            proj.x, proj.y = orig_px, orig_py
        
        # Draw hit effects
        for effect in game_objects.get('hit_effects', []):
            screen_x = int(effect['x']) + camera_x
            screen_y = int(effect['y']) + camera_y
            if effect['alpha'] > 0:
                effect_type = effect.get('type', 'ring')
                
                if effect_type == 'particle':
                    size = max(1, int(effect['radius']))
                    alpha_surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
                    alpha_surf.fill((*effect['color'], int(effect['alpha'])))
                    pygame.draw.circle(alpha_surf, (*effect['color'], int(effect['alpha'])), (size, size), size)
                    self.screen.blit(alpha_surf, (screen_x - size, screen_y - size))
                    
                elif effect_type == 'flash':
                    size = int(effect['radius'])
                    alpha_surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
                    pygame.draw.circle(alpha_surf, (*effect['color'], int(effect['alpha'])), (size, size), size)
                    self.screen.blit(alpha_surf, (screen_x - size, screen_y - size))
                    
                elif effect_type == 'hit_ring':
                    ring_surf = pygame.Surface((effect['radius'] * 2, effect['radius'] * 2), pygame.SRCALPHA)
                    pygame.draw.circle(ring_surf, (*effect['color'], int(effect['alpha'])), 
                                     (effect['radius'], effect['radius']), int(effect['radius']), 2)
                    self.screen.blit(ring_surf, (screen_x - effect['radius'], screen_y - effect['radius']))
    
    def draw_grid(self, camera_x, camera_y, stage=None):
        """Draw infinite scrolling game world with stage-specific terrain."""
        tile_size = 128  # Increased further to reduce number of tiles

        # Convert camera offset to world position
        world_cam_x = -camera_x
        world_cam_y = -camera_y

        # Calculate which tiles are visible on screen
        start_tile_x = int(world_cam_x // tile_size) - 1
        start_tile_y = int(world_cam_y // tile_size) - 1
        end_tile_x = int((world_cam_x + self.screen_width) // tile_size) + 1
        end_tile_y = int((world_cam_y + self.screen_height) // tile_size) + 1

        # Get texture for current stage
        current_texture = None
        if stage and stage.name in self.floor_textures:
            current_texture = self.floor_textures[stage.name]
            # Scale texture to tile_size if needed (do this once or handle in load)
            if current_texture.get_width() != tile_size:
                current_texture = pygame.transform.scale(current_texture, (tile_size, tile_size))

        # Draw terrain tiles
        for tile_y in range(start_tile_y, end_tile_y + 1):
            for tile_x in range(start_tile_x, end_tile_x + 1):
                screen_x = tile_x * tile_size + camera_x
                screen_y = tile_y * tile_size + camera_y
                
                if current_texture:
                    self.screen.blit(current_texture, (screen_x, screen_y))
                elif stage:
                    self._draw_stage_specific_tile(self.screen, screen_x, screen_y, tile_size, tile_x, tile_y, stage.name)
                else:
                    self._draw_stone_tile(self.screen, screen_x, screen_y, tile_size, tile_x, tile_y)
    
    def _draw_stone_tile(self, screen, x, y, size, tile_x, tile_y):
        """Draw a clean stone floor tile with subtle texture."""
        # Base stone color - uniform gray
        base_color = (118, 116, 113)
        
        # Fill base
        pygame.draw.rect(screen, base_color, (x, y, size, size))
        
        # Enhanced stone texture - more detailed noise for grain feel
        for i in range(12):
            nx = self._simple_rng(tile_x * 13 + i, tile_y * 7) % (size - 4) + 2
            ny = self._simple_rng(tile_x * 7, tile_y * 13 + i) % (size - 4) + 2
            brightness = self._simple_rng(tile_x * 3 + i, tile_y * 11 + i) % 15 - 7
            noise_color = tuple(max(0, min(255, c + brightness)) for c in base_color)
            pygame.draw.rect(screen, noise_color, (x + nx, y + ny, 1, 1))
        
        # Add occasional darker spots for wear
        if self._simple_rng(tile_x, tile_y, seed=999) % 30 == 0:
            wear_x = self._simple_rng(tile_x * 17, tile_y * 19) % (size - 4) + 2
            wear_y = self._simple_rng(tile_x * 23, tile_y * 29) % (size - 4) + 2
            wear_size = self._simple_rng(tile_x * 31, tile_y * 37) % 3 + 1
            wear_color = (max(0, base_color[0] - 20), max(0, base_color[1] - 20), max(0, base_color[2] - 20))
            pygame.draw.rect(screen, wear_color, (x + wear_x, y + wear_y, wear_size, wear_size))
        
        # Subtle grain lines
        grain_color = (108, 106, 103)
        for i in range(2):
            gy = self._simple_rng(tile_x * 17 + i, tile_y * 23 + i) % (size - 8) + 4
            pygame.draw.line(screen, grain_color, (x + 2, y + gy), (x + size - 2, y + gy), 1)
        
        # Tile border - enhanced edge lines for depth
        edge_color = (82, 80, 77)
        # Top and left edges (darker)
        pygame.draw.line(screen, edge_color, (x, y), (x + size, y), 2)
        pygame.draw.line(screen, edge_color, (x, y), (x, y + size), 2)
        # Bottom and right edges (slightly lighter for depth)
        edge_light = (95, 93, 90)
        pygame.draw.line(screen, edge_light, (x, y + size - 1), (x + size, y + size - 1), 1)
        pygame.draw.line(screen, edge_light, (x + size - 1, y), (x + size - 1, y + size), 1)
        
        # Add subtle highlight for 3D effect
        highlight_color = (min(255, base_color[0] + 15), min(255, base_color[1] + 15), min(255, base_color[2] + 15))
        pygame.draw.line(screen, highlight_color, (x + 1, y + 1), (x + size - 2, y + 1), 1)
        pygame.draw.line(screen, highlight_color, (x + 1, y + 1), (x + 1, y + size - 2), 1)

    def _draw_stage_specific_tile(self, screen, x, y, size, tile_x, tile_y, stage_name):
        """Draw stage-specific floor tiles with thematic textures."""
        if stage_name == "Mad Forest":
            self._draw_forest_tile(screen, x, y, size, tile_x, tile_y)
        elif stage_name == "Inlaid Library":
            self._draw_library_tile(screen, x, y, size, tile_x, tile_y)
        elif stage_name == "Dairy Plant":
            self._draw_factory_tile(screen, x, y, size, tile_x, tile_y)
        elif stage_name == "Gallo Tower":
            self._draw_tower_tile(screen, x, y, size, tile_x, tile_y)
        elif stage_name == "Bone Zone":
            self._draw_bone_zone_tile(screen, x, y, size, tile_x, tile_y)
        else:
            # Fallback to standard stone tile
            self._draw_stone_tile(screen, x, y, size, tile_x, tile_y)

    def _draw_forest_tile(self, screen, x, y, size, tile_x, tile_y):
        """Vẽ lại nền Mad Forest: Xanh cỏ tối, có ô vuông và chi tiết nhỏ."""
        # 1. Màu nền cỏ tối (đặc trưng của Mad Forest)
        base_color = (20, 35, 15)
        pygame.draw.rect(screen, base_color, (x, y, size, size))
        
        # 2. Thêm các đốm cỏ sáng màu hơn để tạo bề mặt (Noise)
        grass_color = (28, 48, 22)
        for i in range(25):
            gx = self._simple_rng(i, 10) % (size - 4)
            gy = self._simple_rng(i, 20) % (size - 4)
            pygame.draw.rect(screen, grass_color, (x + gx, y + gy, 2, 2))

        # 3. Thêm một vài mảng đất nhỏ
        dirt_color = (35, 30, 20)
        for i in range(3):
            dx = self._simple_rng(i, 50) % (size - 10)
            dy = self._simple_rng(i, 60) % (size - 10)
            pygame.draw.rect(screen, dirt_color, (x + dx, y + dy, 4, 3))

        # 4. QUAN TRỌNG: Viền ô vuông (Grid)
        # Mad Forest có các ô vuông ngăn cách rõ ràng
        border_color = (12, 22, 10) # Màu rất tối
        pygame.draw.rect(screen, border_color, (x, y, size, size), 2)
        
        # Thêm bóng đổ nội bộ để tạo chiều sâu cho ô vuông
        pygame.draw.line(screen, (18, 32, 12), (x+2, y+size-2), (x+size-2, y+size-2), 1)
        pygame.draw.line(screen, (18, 32, 12), (x+size-2, y+2), (x+size-2, y+size-2), 1)

    def _draw_library_tile(self, screen, x, y, size, tile_x, tile_y):
        """Draw library-themed tile with parchment and ink stains."""
        # Base parchment color
        base_color = (40, 35, 45)
        pygame.draw.rect(screen, base_color, (x, y, size, size))
        
        # Add subtle paper texture
        for i in range(8):
            px = self._simple_rng(tile_x * 13 + i, tile_y * 7) % (size - 2) + 1
            py = self._simple_rng(tile_x * 7, tile_y * 13 + i) % (size - 2) + 1
            brightness = self._simple_rng(tile_x * 3 + i, tile_y * 11 + i) % 10 - 5
            tex_color = tuple(max(0, min(255, c + brightness)) for c in base_color)
            pygame.draw.rect(screen, tex_color, (x + px, y + py, 1, 1))
        
        # Add ink blotches (dark purple/black)
        ink_color = (20, 10, 30)
        for i in range(3):
            ix = self._simple_rng(tile_x * 17 + i, tile_y * 19) % (size - 4) + 2
            iy = self._simple_rng(tile_x * 23, tile_y * 29 + i) % (size - 4) + 2
            isize = self._simple_rng(tile_x * 31, tile_y * 37 + i) % 3 + 1
            pygame.draw.rect(screen, ink_color, (x + ix, y + iy, isize, isize))
        
        # Add occasional rune marks (glowing)
        if self._simple_rng(tile_x, tile_y, seed=222) % 100 == 0:
            rx = self._simple_rng(tile_x * 41, tile_y * 43) % (size - 6) + 3
            ry = self._simple_rng(tile_x * 47, tile_y * 53) % (size - 6) + 3
            # Animated glow based on time
            glow = int(100 + 100 * np.sin(pygame.time.get_ticks() / 200 + tile_x * 10 + tile_y * 10))
            rune_color = (glow//2, 0, glow//2)  # Purple glow
            pygame.draw.rect(screen, rune_color, (x + rx, y + ry, 2, 2))
        
        # Tile border with library theme
        self._draw_tile_border(screen, x, y, size, (80, 60, 80), (120, 100, 120))

    def _draw_factory_tile(self, screen, x, y, size, tile_x, tile_y):
        """Draw factory-themed tile with metal and oil stains."""
        # Base metal color
        base_color = (45, 40, 35)
        pygame.draw.rect(screen, base_color, (x, y, size, size))
        
        # Add metal texture (scattered lighter/darker spots)
        for i in range(10):
            mx = self._simple_rng(tile_x * 11 + i, tile_y * 13) % (size - 2) + 1
            my = self._simple_rng(tile_x * 17, tile_y * 19 + i) % (size - 2) + 1
            brightness = self._simple_rng(tile_x * 3 + i, tile_y * 11 + i) % 15 - 7
            tex_color = tuple(max(0, min(255, c + brightness)) for c in base_color)
            pygame.draw.rect(screen, tex_color, (x + mx, y + my, 1, 1))
        
        # Add oil stains (dark rainbow-like)
        for i in range(4):
            ox = self._simple_rng(tile_x * 23 + i, tile_y * 29) % (size - 6) + 3
            oy = self._simple_rng(tile_x * 31, tile_y * 37 + i) % (size - 6) + 3
            osize = self._simple_rng(tile_x * 41, tile_y * 43 + i) % 2 + 1
            # Animated oil slick colors
            oil_phase = (pygame.time.get_ticks() / 300 + tile_x * 10 + tile_y * 10) % (2 * np.pi)
            oil_color = (
                int(100 + 50 * np.sin(oil_phase)),
                int(50 + 50 * np.cos(oil_phase * 1.5)),
                int(30 + 30 * np.sin(oil_phase * 2))
            )
            pygame.draw.rect(screen, oil_color, (x + ox, y + oy, osize, osize))
        
        # Add occasional rivets or bolts
        if self._simple_rng(tile_x, tile_y, seed=333) % 40 == 0:
            bx = self._simple_rng(tile_x * 47, tile_y * 53) % (size - 4) + 2
            by = self._simple_rng(tile_x * 59, tile_y * 61) % (size - 4) + 2
            bolt_color = (180, 180, 180)
            pygame.draw.rect(screen, bolt_color, (x + bx, y + by, 2, 2))
            pygame.draw.rect(screen, (100, 100, 100), (x + bx, y + by, 2, 2), 1)
        
        # Tile border with factory theme
        self._draw_tile_border(screen, x, y, size, (100, 90, 80), (150, 140, 130))

    def _draw_tower_tile(self, screen, x, y, size, tile_x, tile_y):
        """Draw tower-themed tile with stone bricks and moss."""
        # Base stone color
        base_color = (35, 35, 50)
        pygame.draw.rect(screen, base_color, (x, y, size, size))
        
        # Add brick pattern (darker lines)
        brick_color = (25, 25, 40)
        # Horizontal mortar lines every 8 pixels
        for by in range(0, size, 8):
            pygame.draw.line(screen, brick_color, (x, y + by), (x + size, y + by), 1)
        # Vertical mortar lines every 8 pixels (offset for brick pattern)
        for bx in range(4, size, 8):  # Offset by 4 for staggered bricks
            pygame.draw.line(screen, brick_color, (x + bx, y), (x + bx, y + size), 1)
        
        # Add moss in corners and cracks
        moss_color = (40, 50, 40)
        if self._simple_rng(tile_x, tile_y, seed=444) % 20 == 0:
            mx = self._simple_rng(tile_x * 61, tile_y * 67) % (size - 3) + 1
            my = self._simple_rng(tile_x * 71, tile_y * 73) % (size - 3) + 1
            pygame.draw.rect(screen, moss_color, (x + mx, y + my, 2, 2))
        
        # Add occasional torch marks (flickering)
        if self._simple_rng(tile_x, tile_y, seed=555) % 30 == 0:
            tx = self._simple_rng(tile_x * 79, tile_y * 83) % (size - 4) + 2
            ty = self._simple_rng(tile_x * 89, tile_y * 97) % (size - 4) + 2
            # Flickering torch light
            flicker = int(150 + 100 * np.sin(pygame.time.get_ticks() / 150 + tile_x * 20 + tile_y * 20))
            torch_color = (min(255, flicker), min(200, flicker//2), 50)
            pygame.draw.rect(screen, torch_color, (x + tx, y + ty, 2, 2))
        
        # Tile border with tower theme
        self._draw_tile_border(screen, x, y, size, (60, 60, 80), (100, 100, 150))

    def _draw_bone_zone_tile(self, screen, x, y, size, tile_x, tile_y):
        """Draw bone zone-themed tile with bone fragments and dark earth."""
        # Base dark earth color
        base_color = (25, 25, 25)
        pygame.draw.rect(screen, base_color, (x, y, size, size))
        
        # Add bone fragments (off-white)
        bone_color = (200, 180, 160)
        for i in range(5):
            bx = self._simple_rng(tile_x * 11 + i, tile_y * 13) % (size - 4) + 2
            by = self._simple_rng(tile_x * 17, tile_y * 19 + i) % (size - 4) + 2
            bsize = self._simple_rng(tile_x * 23, tile_y * 29 + i) % 3 + 1
            # Orient bones randomly
            if self._simple_rng(tile_x * 31, tile_y * 37 + i) % 2:
                pygame.draw.rect(screen, bone_color, (x + bx, y + by, bsize, 1))
            else:
                pygame.draw.rect(screen, bone_color, (x + bx, y + by, 1, bsize))
        
        # Add dark spots (deeper shadows/pits)
        pit_color = (10, 10, 15)
        for i in range(3):
            px = self._simple_rng(tile_x * 41 + i, tile_y * 43) % (size - 6) + 3
            py = self._simple_rng(tile_x * 47, tile_y * 53 + i) % (size - 6) + 3
            psize = self._simple_rng(tile_x * 59, tile_y * 61 + i) % 2 + 1
            pygame.draw.rect(screen, pit_color, (x + px, y + py, psize, psize))
        
        # Add occasional skull fragments (darker and more detailed)
        if self._simple_rng(tile_x, tile_y, seed=666) % 50 == 0:
            sx = self._simple_rng(tile_x * 67, tile_y * 71) % (size - 6) + 3
            sy = self._simple_rng(tile_x * 73, tile_y * 79) % (size - 6) + 3
            skull_color = (150, 140, 130)
            pygame.draw.rect(screen, skull_color, (x + sx, y + sy, 2, 2))
            pygame.draw.rect(screen, (100, 90, 80), (x + sx, y + sy, 2, 2), 1)
        
        # Tile border with bone zone theme
        self._draw_tile_border(screen, x, y, size, (50, 50, 60), (80, 80, 100))

    def _draw_tile_border(self, screen, x, y, size, dark_color, light_color):
        """Draw enhanced tile border with shadow and highlight for 3D effect."""
        # Top and left edges (darker for shadow)
        pygame.draw.line(screen, dark_color, (x, y), (x + size, y), 2)
        pygame.draw.line(screen, dark_color, (x, y), (x, y + size), 2)
        # Bottom and right edges (lighter for highlight)
        pygame.draw.line(screen, light_color, (x, y + size - 1), (x + size, y + size - 1), 1)
        pygame.draw.line(screen, light_color, (x + size - 1, y), (x + size - 1, y + size), 1)
        
        # Add subtle inner highlight
        inner_light = tuple(min(255, c + 20) for c in light_color)
        pygame.draw.line(screen, inner_light, (x + 1, y + 1), (x + size - 2, y + 1), 1)
        pygame.draw.line(screen, inner_light, (x + 1, y + 1), (x + 1, y + size - 2), 1)
    
    def _draw_decorations_infinite(self, camera_x, camera_y, tile_size, start_x, start_y, end_x, end_y):
        """Draw stage-specific decorations for infinite world."""
        for tile_y in range(start_y, end_y + 1):
            for tile_x in range(start_x, end_x + 1):
                screen_x = tile_x * tile_size + camera_x
                screen_y = tile_y * tile_size + camera_y

                # Use tile coords as seed for decoration placement
                dec_val = self._simple_rng(tile_x, tile_y, seed=123)

                # IMPORTANT: Disabled procedural decorations as they cause lag.
                # Better to include them in the floor texture image itself.
                if dec_val % 100 > 2: # Further reduced to 2% if you still want some
                    continue
                
                dec_type = dec_val % 8  # More decoration types
                dx = self._simple_rng(tile_x * 5, tile_y * 5, seed=99) % 40 + 12
                dy = self._simple_rng(tile_x * 11, tile_y * 11, seed=77) % 40 + 12

                if dec_type == 0:
                    self._draw_rock(screen_x + dx, screen_y + dy, 6)
                elif dec_type == 1:
                    self._draw_crack(screen_x + dx, screen_y + dy)
                elif dec_type == 2:
                    self._draw_barrel(screen_x + dx, screen_y + dy)
                elif dec_type == 3:
                    self._draw_crate(screen_x + dx, screen_y + dy)
                elif dec_type == 4:
                    self._draw_ruins(screen_x + dx, screen_y + dy)
                elif dec_type == 5:
                    self._draw_bone_pile(screen_x + dx, screen_y + dy)
                elif dec_type == 6:
                    self._draw_torch(screen_x + dx, screen_y + dy)
                elif dec_type == 7:
                    self._draw_grave_marker(screen_x + dx, screen_y + dy)
    
    def _draw_crack(self, x, y):
        """Draw a floor crack."""
        crack_color = (55, 53, 51)
        pygame.draw.line(self.screen, crack_color, (x - 8, y - 3), (x + 2, y + 2), 2)
        pygame.draw.line(self.screen, crack_color, (x + 2, y + 2), (x + 10, y - 1), 2)
        pygame.draw.line(self.screen, crack_color, (x - 2, y), (x, y + 8), 1)
    
    def _draw_barrel(self, x, y):
        """Draw a wooden barrel."""
        # Barrel body
        barrel_color = (100, 70, 40)
        pygame.draw.ellipse(self.screen, barrel_color, (x - 6, y - 8, 12, 16))
        # Barrel bands
        band_color = (60, 60, 60)
        pygame.draw.ellipse(self.screen, band_color, (x - 7, y - 4, 14, 3), 1)
        pygame.draw.ellipse(self.screen, band_color, (x - 7, y + 2, 14, 3), 1)
    
    def _draw_crate(self, x, y):
        """Draw a wooden crate."""
        crate_color = (110, 80, 45)
        pygame.draw.rect(self.screen, crate_color, (x - 7, y - 7, 14, 14))
        # Cross pattern
        pygame.draw.line(self.screen, (80, 60, 35), (x - 7, y), (x + 7, y), 2)
        pygame.draw.line(self.screen, (80, 60, 35), (x, y - 7), (x, y + 7), 2)
        # Nails
        nail_color = (80, 80, 80)
        pygame.draw.circle(self.screen, nail_color, (x - 5, y - 5), 1)
        pygame.draw.circle(self.screen, nail_color, (x + 5, y - 5), 1)
        pygame.draw.circle(self.screen, nail_color, (x - 5, y + 5), 1)
        pygame.draw.circle(self.screen, nail_color, (x + 5, y + 5), 1)

    def _simple_rng(self, x, y, seed=42):
        """Fast simple hash function for deterministic random values."""
        val = (x * 374761393 + y * 668265263 + seed * 1274126177) & 0xFFFFFFFF
        return (val >> 16) ^ val
    
    def _draw_rock(self, x, y, size):
        """Draw a rock."""
        # Main rock body
        rock_color = (70, 70, 75)
        pygame.draw.ellipse(self.screen, rock_color, (x - size, y - size // 2, size * 2, size))
        
        # Highlight
        highlight_color = (90, 90, 95)
        pygame.draw.ellipse(self.screen, highlight_color, (x - size // 2, y - size // 2 + 2, size, size // 2))
        
        # Shadow
        shadow_color = (50, 50, 55)
        pygame.draw.ellipse(self.screen, shadow_color, (x - size + 2, y + 2, size * 2 - 4, size // 3))
    
    def _draw_grass_tuft(self, x, y):
        """Draw a grass tuft."""
        grass_color = (60, 90, 40)
        for i in range(5):
            offset_x = x + (i - 2) * 4
            offset_y = y - ((self._simple_rng(i, int(x), 11) % 6))
            pygame.draw.line(self.screen, grass_color, (offset_x, y), 
                           (offset_x + self._simple_rng(i, int(y), 22) % 7 - 3, offset_y - 8), 2)
    
    def _draw_dead_tree(self, x, y):
        """Draw a dead tree."""
        trunk_color = (60, 40, 25)
        # Trunk
        pygame.draw.rect(self.screen, trunk_color, (x - 3, y - 25, 6, 30))
        # Branches
        pygame.draw.line(self.screen, trunk_color, (x, y - 20), (x - 12, y - 30), 3)
        pygame.draw.line(self.screen, trunk_color, (x, y - 18), (x + 10, y - 28), 3)
        pygame.draw.line(self.screen, trunk_color, (x, y - 25), (x + 8, y - 35), 2)
    
    def _draw_ruins(self, x, y):
        """Draw ruins/debris."""
        stone_color = (85, 80, 75)
        # Broken wall pieces
        pygame.draw.rect(self.screen, stone_color, (x - 15, y - 8, 12, 16))
        pygame.draw.rect(self.screen, stone_color, (x + 5, y - 12, 10, 20))
        # Rubble
        pygame.draw.polygon(self.screen, stone_color, [(x - 5, y + 8), (x + 8, y + 5), (x + 3, y + 12)])
    
    def _draw_flowers(self, x, y):
        """Draw flowers."""
        # Stem
        pygame.draw.line(self.screen, (50, 80, 40), (x, y), (x, y - 10), 2)
        # Flower petals
        petal_colors = [(255, 100, 100), (255, 200, 100), (200, 100, 255), (255, 150, 200)]
        color_idx = self._simple_rng(int(x), int(y), 33) % len(petal_colors)
        color = petal_colors[color_idx]
        for angle in range(0, 360, 60):
            rad = math.radians(angle)
            px = x + int(4 * math.cos(rad))
            py = y - 10 + int(4 * math.sin(rad))
            pygame.draw.circle(self.screen, color, (px, py), 2)
        pygame.draw.circle(self.screen, (255, 255, 150), (x, y - 10), 2)
    
    def _draw_mushrooms(self, x, y):
        """Draw mushroom cluster."""
        # Stems
        pygame.draw.rect(self.screen, (200, 190, 170), (x - 4, y - 6, 3, 8))
        pygame.draw.rect(self.screen, (200, 190, 170), (x + 2, y - 8, 3, 10))
        # Caps
        pygame.draw.ellipse(self.screen, (150, 50, 50), (x - 6, y - 10, 7, 5))
        pygame.draw.ellipse(self.screen, (150, 50, 50), (x, y - 12, 7, 5))
        # Spots
        pygame.draw.circle(self.screen, (255, 255, 255), (x - 3, y - 8), 1)
        pygame.draw.circle(self.screen, (255, 255, 255), (x + 4, y - 10), 1)

    def _draw_bone_pile(self, x, y):
        """Draw a pile of bones for Bone Zone stage."""
        bone_color = (200, 180, 160)
        # Draw scattered bone fragments
        for i in range(6):
            bx = self._simple_rng(x, y, seed=i*13) % 8 - 4
            by = self._simple_rng(x, y, seed=i*17) % 6 - 3
            if self._simple_rng(x, y, seed=i*19) % 2:
                pygame.draw.line(self.screen, bone_color, (x + bx, y + by), (x + bx + 3, y + by), 1)
            else:
                pygame.draw.line(self.screen, bone_color, (x + bx, y + by), (x + bx, y + by + 3), 1)
        
        # Add a larger bone piece
        px = self._simple_rng(x, y, seed=999) % 6 - 3
        py = self._simple_rng(x, y, seed=888) % 6 - 3
        pygame.draw.rect(self.screen, bone_color, (x + px, y + py, 4, 1))

    def _draw_torch(self, x, y):
        """Draw a torch with flickering flame."""
        # Torch stick
        stick_color = (100, 50, 0)
        pygame.draw.rect(self.screen, stick_color, (x - 1, y - 8, 2, 8))
        
        # Flickering flame
        flame_height = self._simple_rng(x, y, seed=777) % 3 + 2  # 2-4 pixels high
        flicker = int(pygame.time.get_ticks() / 100) % 3
        flame_color = (255, 100 + flicker*30, 0)  # Orange-yellow flicker
        
        # Flame shape
        pygame.draw.rect(self.screen, flame_color, (x - 2, y - 8 - flame_height, 4, flame_height))
        pygame.draw.circle(self.screen, flame_color, (x, y - 8 - flame_height - 1), 2)

    def _draw_grave_marker(self, x, y):
        """Draw a simple grave marker/tombstone."""
        # Base stone
        stone_color = (100, 100, 110)
        pygame.draw.rect(self.screen, stone_color, (x - 2, y - 6, 4, 6))
        
        # Top rounded part
        pygame.draw.arc(self.screen, stone_color, (x - 3, y - 8, 6, 4), 0, np.pi, 1)
        
        # Crack detail
        if self._simple_rng(x, y, seed=555) % 3 == 0:
            crack_color = (80, 80, 90)
            pygame.draw.line(self.screen, crack_color, (x - 1, y - 4), (x - 1, y - 1), 1)
    
    def draw_ui(self, player, score, survival_time, difficulty, gesture_text, show_camera, camera_frame, camera_preview_rect, extra_info=None):
        """Draw game UI (HUD)."""
        # Player UI
        player.draw_ui(self.screen, self.screen_width)

        # Score and time (mm:ss format)
        minutes = int(survival_time) // 60
        seconds = int(survival_time) % 60
        time_display = f"{minutes:02d}:{seconds:02d}"

        # Get extra info
        kill_count = extra_info.get('kill_count', 0) if extra_info else 0
        boss_timer = extra_info.get('boss_timer', 0) if extra_info else 0
        enemies_frozen = extra_info.get('enemies_frozen', False) if extra_info else False

        # Score
        score_text = self.font.render(f"Score: {score}", True, (255, 255, 255))
        self.screen.blit(score_text, (self.screen_width - 200, 20))

        # Timer
        time_text = self.font.render(f"Time: {time_display}", True, (255, 255, 255))
        self.screen.blit(time_text, (self.screen_width - 200, 55))

        # Kill counter
        kill_text = self.font.render(f"Kills: {kill_count}", True, (255, 100, 100))
        self.screen.blit(kill_text, (self.screen_width - 200, 90))

        # Wave/Difficulty
        difficulty_text = self.font.render(f"Wave: {difficulty}", True, (255, 150, 150))
        self.screen.blit(difficulty_text, (self.screen_width - 200, 160))

        # Boss timer countdown
        if boss_timer > 0:
            boss_minutes = int(boss_timer) // 60
            boss_seconds = int(boss_timer) % 60
            boss_display = f"{boss_minutes:02d}:{boss_seconds:02d}"
            boss_text = self.font.render(f"Boss: {boss_display}", True, (255, 100, 50))
            self.screen.blit(boss_text, (self.screen_width - 200, 195))

        # Frozen indicator
        if enemies_frozen:
            frozen_text = self.font.render("FROZEN", True, (100, 200, 255))
            self.screen.blit(frozen_text, (self.screen_width - 200, 230))

        # Gesture indicator
        gesture_surface = self.font.render(gesture_text, True, (0, 255, 255))
        self.screen.blit(gesture_surface, (self.screen_width - 200, 265))

        # Camera preview
        if show_camera and camera_frame is not None:
            self.draw_camera_preview(camera_frame, camera_preview_rect)

    def draw_ability_hud(self, screen, ability_system):
        """Draw abilities HUD at top center."""
        # Load ability icons
        fist_icon = None
        open_icon = None
        point_icon = None
        try:
            fist_icon = pygame.image.load("sprites/abilities/hand_fist.png").convert_alpha()
            open_icon = pygame.image.load("sprites/abilities/hand_open.png").convert_alpha()
            point_icon = pygame.image.load("sprites/abilities/hand_point.png").convert_alpha()
        except:
            pass

        # Draw 2 ability slots at top center
        slot_width = 100
        slot_height = 70
        slot_gap = 15
        total_width = slot_width * 2 + slot_gap
        start_x = (self.screen_width - total_width) // 2
        start_y = 10

        for i in range(2):
            slot_x = start_x + i * (slot_width + slot_gap)
            ability_info = ability_system.get_ability_info(i)

            if not ability_info:
                # Empty slot
                pygame.draw.rect(screen, (40, 40, 40), (slot_x, start_y, slot_width, slot_height), border_radius=8)
                pygame.draw.rect(screen, (80, 80, 80), (slot_x, start_y, slot_width, slot_height), 2, border_radius=8)
                font = pygame.font.Font(None, 20)
                text = font.render("Empty", True, (120, 120, 120))
                text_rect = text.get_rect(center=(slot_x + slot_width // 2, start_y + slot_height // 2))
                screen.blit(text, text_rect)
                continue

            # Background
            if ability_info['is_ready']:
                bg_color = (60, 60, 80)
                border_color = ability_info['color']
            else:
                bg_color = (40, 40, 40)
                border_color = (80, 80, 80)

            pygame.draw.rect(screen, bg_color, (slot_x, start_y, slot_width, slot_height), border_radius=8)
            pygame.draw.rect(screen, border_color, (slot_x, start_y, slot_width, slot_height), 2, border_radius=8)

            # Cooldown overlay
            if not ability_info['is_ready']:
                cooldown_height = int(slot_height * (ability_info['cooldown_percent'] / 100))
                overlay = pygame.Surface((slot_width, cooldown_height))
                overlay.fill((0, 0, 0))
                overlay.set_alpha(150)
                screen.blit(overlay, (slot_x, start_y + slot_height - cooldown_height))

            # Ability name
            font = pygame.font.Font(None, 20)
            name_text = font.render(ability_info['name'], True, (255, 255, 255))
            name_rect = name_text.get_rect(center=(slot_x + slot_width // 2, start_y + 15))
            screen.blit(name_text, name_rect)

            # Status text
            if ability_info['is_ready']:
                status_text = font.render("Ready!", True, (100, 255, 100))
            else:
                status_text = font.render(f"{ability_info['current_cooldown']:.1f}s", True, (200, 200, 200))
            status_rect = status_text.get_rect(center=(slot_x + slot_width // 2, start_y + 32))
            screen.blit(status_text, status_rect)

            # Hand gesture icon
            hand_icon = fist_icon if ability_info['gesture'] == 'both_fists' else open_icon
            if hand_icon:
                icon_scaled = pygame.transform.scale(hand_icon, (24, 24))
                screen.blit(icon_scaled, (slot_x + slot_width // 2 - 12, start_y + 42))

            # Gesture text
            gesture_text = font.render("✊✊" if ability_info['gesture'] == 'both_fists' else "🖐️🖐️", True, (180, 180, 180))
            # Use text instead of emoji
            gesture_label = "Fists" if ability_info['gesture'] == 'both_fists' else "Palms"
            gesture_text = font.render(gesture_label, True, (150, 150, 150))
            gesture_rect = gesture_text.get_rect(center=(slot_x + slot_width // 2, start_y + 58))
            screen.blit(gesture_text, gesture_rect)
    
    def draw_camera_preview(self, camera_frame, rect):
        """Draw camera preview in corner."""
        x, y, width, height = rect
        
        frame = cv2.resize(camera_frame, (width, height))
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame = np.transpose(frame, (1, 0, 2))
        
        camera_surface = pygame.surfarray.make_surface(frame)
        self.screen.blit(camera_surface, (x, y))
        
        pygame.draw.rect(self.screen, (255, 255, 255), (x, y, width, height), 2)
    
    def draw_buff_icon(self, screen, x, y, buff_name, size=60):
        """Draw a custom icon for each buff type."""
        icon_surf = pygame.Surface((size, size), pygame.SRCALPHA)
        center = size // 2
        
        if "Damage" in buff_name or "damage" in buff_name.lower():
            pygame.draw.line(icon_surf, (255, 255, 255), (15, 15), (45, 45), 4)
            pygame.draw.line(icon_surf, (255, 255, 255), (45, 15), (15, 45), 4)
            pygame.draw.circle(icon_surf, (255, 100, 100), (center, center), 8)
            
        elif "firespeed" in buff_name.lower() or "fire" in buff_name.lower():
            pygame.draw.polygon(icon_surf, (255, 200, 50), [(center, 10), (20, 45), (center, 35), (40, 45)])
            pygame.draw.polygon(icon_surf, (255, 100, 50), [(center, 20), (25, 45), (center, 38), (35, 45)])
        
        elif "projectile" in buff_name.lower():
            for i in range(3):
                y_pos = 15 + i * 15
                pygame.draw.line(icon_surf, (255, 200, 100), (10, y_pos), (45, y_pos), 3)
                pygame.draw.polygon(icon_surf, (255, 200, 100), [(45, y_pos), (38, y_pos-4), (38, y_pos+4)])
                                
        elif "Speed" in buff_name and "Projectile" not in buff_name:
            for i in range(3):
                y_pos = 15 + i * 15
                width = 40 - i * 10
                pygame.draw.line(icon_surf, (100, 255, 100), (center - width//2, y_pos), (center + width//2, y_pos), 3)
                               
        elif "crit" in buff_name.lower():
            points = []
            for i in range(5):
                angle = i * 2 * math.pi / 5 - math.pi / 2
                points.append((center + 18 * math.cos(angle), center + 18 * math.sin(angle)))
            pygame.draw.polygon(icon_surf, (255, 50, 255), points)
            
        elif "bounce" in buff_name.lower():
            pygame.draw.arc(icon_surf, (100, 255, 255), (10, 15, 35, 25), math.pi, 2*math.pi, 3)
            pygame.draw.arc(icon_surf, (100, 255, 255), (20, 25, 35, 25), 0, math.pi, 3)
            pygame.draw.circle(icon_surf, (255, 255, 255), (48, 27), 4)
            
        elif "explosion" in buff_name.lower():
            pygame.draw.circle(icon_surf, (255, 100, 50), (center, center), 20)
            pygame.draw.circle(icon_surf, (255, 200, 50), (center, center), 12)
            pygame.draw.circle(icon_surf, (255, 255, 100), (center, center), 6)
                              
        elif "HP" in buff_name or "hp" in buff_name.lower():
            pygame.draw.circle(icon_surf, (255, 50, 50), (center - 8, 25), 12)
            pygame.draw.circle(icon_surf, (255, 50, 50), (center + 8, 25), 12)
            pygame.draw.polygon(icon_surf, (255, 50, 50), [(center - 20, 25), (center + 20, 25), (center, 50)])
        
        elif "reduction" in buff_name.lower():
            pygame.draw.polygon(icon_surf, (150, 150, 255), [(center, 10), (15, 20), (15, 40), (center, 50), (45, 40), (45, 20)])
            pygame.draw.line(icon_surf, (255, 255, 255), (center, 18), (center, 42), 3)
            pygame.draw.polygon(icon_surf, (255, 255, 255), [(center-6, 35), (center+6, 35), (center, 45)])
                              
        elif "Regen" in buff_name or "regen" in buff_name.lower():
            pygame.draw.rect(icon_surf, (50, 255, 50), (center - 5, 15, 10, 30))
            pygame.draw.rect(icon_surf, (50, 255, 50), (center - 15, 25, 30, 10))
            
        elif "aura" in buff_name.lower():
            for i in range(3):
                radius = 8 + i * 8
                alpha = 255 - i * 60
                pygame.draw.circle(icon_surf, (255, 150, 50, alpha), (center, center), radius, 2)
            pygame.draw.circle(icon_surf, (255, 200, 100), (center, center), 5)
            
        elif "shockwave" in buff_name.lower():
            for i in range(4):
                radius = 8 + i * 7
                pygame.draw.circle(icon_surf, (255, 255, 100), (center, center), radius, 2)
            pygame.draw.line(icon_surf, (255, 255, 255), (center, 5), (center, 55), 3)
            
        elif "standing" in buff_name.lower():
            pygame.draw.rect(icon_surf, (100, 255, 100), (center-8, 10, 16, 30), 2)
            pygame.draw.line(icon_surf, (100, 255, 100), (center, 10), (center, 40), 2)
            pygame.draw.circle(icon_surf, (100, 255, 100), (center, 10), 5)
            pygame.draw.circle(icon_surf, (100, 255, 100), (center, 40), 5)
                               
        elif "Shield" in buff_name or "shield" in buff_name.lower():
            pygame.draw.polygon(icon_surf, (100, 150, 255), [(center, 10), (15, 20), (15, 35), (center, 50), (45, 35), (45, 20)])
            pygame.draw.line(icon_surf, (200, 220, 255), (center, 15), (center, 45), 2)
            
        elif "Magnet" in buff_name or "magnet" in buff_name.lower():
            pygame.draw.arc(icon_surf, (100, 255, 255), (15, 25, 30, 20), 0, math.pi, 3)
            pygame.draw.line(icon_surf, (100, 255, 255), (15, 15), (15, 35), 3)
            pygame.draw.line(icon_surf, (100, 255, 255), (45, 15), (45, 35), 3)
            pygame.draw.circle(icon_surf, (255, 50, 50), (15, 38), 4)
            pygame.draw.circle(icon_surf, (255, 50, 50), (45, 38), 4)
        
        # NEW SPECIAL PROJECTILE ICONS
        elif "dualshot" in buff_name.lower() or "dual" in buff_name.lower():
            # Two arrows
            pygame.draw.line(icon_surf, (255, 150, 50), (10, 20), (40, 20), 3)
            pygame.draw.line(icon_surf, (255, 150, 50), (10, 40), (40, 40), 3)
            pygame.draw.polygon(icon_surf, (255, 150, 50), [(40, 16), (48, 20), (40, 24)])
            pygame.draw.polygon(icon_surf, (255, 150, 50), [(40, 36), (48, 40), (40, 44)])
            
        elif "tripleshot" in buff_name.lower() or "triple" in buff_name.lower():
            # Three arrows
            for y_pos in [15, 30, 45]:
                pygame.draw.line(icon_surf, (255, 100, 255), (10, y_pos), (40, y_pos), 2)
                pygame.draw.polygon(icon_surf, (255, 100, 255), [(40, y_pos-3), (47, y_pos), (40, y_pos+3)])
            
        elif "piercing" in buff_name.lower():
            # Arrow through target
            pygame.draw.circle(icon_surf, (200, 200, 255), (30, 30), 12)
            pygame.draw.line(icon_surf, (255, 255, 255), (5, 30), (55, 30), 3)
            pygame.draw.polygon(icon_surf, (255, 255, 255), [(55, 26), (62, 30), (55, 34)])
            
        elif buff_name.lower() == "fire" or "fire" in buff_name.lower():
            # Flame
            pygame.draw.polygon(icon_surf, (255, 80, 20), [(30, 8), (15, 45), (30, 35), (45, 45)])
            pygame.draw.polygon(icon_surf, (255, 150, 50), [(30, 15), (20, 45), (30, 38), (40, 45)])
            
        elif buff_name.lower() == "ice" or "ice" in buff_name.lower():
            # Snowflake
            pygame.draw.line(icon_surf, (100, 200, 255), (30, 10), (30, 50), 2)
            pygame.draw.line(icon_surf, (100, 200, 255), (10, 30), (50, 30), 2)
            pygame.draw.line(icon_surf, (100, 200, 255), (15, 15), (45, 45), 2)
            pygame.draw.line(icon_surf, (100, 200, 255), (45, 15), (15, 45), 2)
            pygame.draw.circle(icon_surf, (150, 220, 255), (30, 30), 5)
            
        elif "lightning" in buff_name.lower():
            # Lightning bolt
            pygame.draw.polygon(icon_surf, (255, 255, 100), 
                              [(35, 8), (20, 28), (30, 28), (25, 52), (40, 25), (30, 25)])
            
        elif "split" in buff_name.lower():
            # Bullet splitting into 3
            pygame.draw.circle(icon_surf, (200, 100, 255), (15, 30), 6)
            for angle in [-30, 0, 30]:
                rad = math.radians(angle)
                end_x = 15 + 25 * math.cos(rad)
                end_y = 30 + 25 * math.sin(rad)
                pygame.draw.line(icon_surf, (200, 100, 255), (15, 30), (end_x, end_y), 2)
        else:
            points = []
            for i in range(5):
                angle = i * 2 * math.pi / 5 - math.pi / 2
                points.append((center + 20 * math.cos(angle), center + 20 * math.sin(angle)))
            pygame.draw.polygon(icon_surf, (255, 255, 100), points)
        
        screen.blit(icon_surf, (x - size//2, y - size//2))

    def draw_stage_select_screen(self, stages):
        """Draw stage selection screen."""
        # Background
        self.screen.fill((20, 20, 30))

        # Title
        title_font = pygame.font.Font(None, 72)
        title_text = title_font.render("SELECT STAGE", True, (255, 255, 255))
        title_rect = title_text.get_rect(center=(self.screen_width // 2, 80))
        self.screen.blit(title_text, title_rect)

        # Stage cards
        card_width = 400
        card_height = 120
        card_gap = 30
        start_x = (self.screen_width - (card_width * 2 + card_gap)) // 2
        start_y = 150

        card_rects = []

        for i, stage in enumerate(stages):
            row = i // 2
            col = i % 2
            card_x = start_x + col * (card_width + card_gap)
            card_y = start_y + row * (card_height + card_gap)
            card_rect = pygame.Rect(card_x, card_y, card_width, card_height)
            card_rects.append(card_rect)

            # Check hover
            mouse_pos = pygame.mouse.get_pos()
            is_hover = card_rect.collidepoint(mouse_pos)
            is_unlocked = stage.unlocked

            # Card background
            if is_hover:
                card_color = tuple(min(255, c + 30) for c in stage.background_color)
                border_color = (255, 215, 0)
            else:
                card_color = stage.background_color
                border_color = (100, 100, 100)

            pygame.draw.rect(self.screen, card_color, card_rect, border_radius=12)
            pygame.draw.rect(self.screen, border_color, card_rect, 3, border_radius=12)

            # Stage name
            name_font = pygame.font.Font(None, 36)
            name_text = name_font.render(stage.name, True, (255, 255, 255))
            self.screen.blit(name_text, (card_x + 20, card_y + 15))

            # Stage description
            desc_font = pygame.font.Font(None, 24)
            desc_text = desc_font.render(stage.description, True, (200, 200, 200))
            self.screen.blit(desc_text, (card_x + 20, card_y + 50))

            # Enemy info
            enemy_font = pygame.font.Font(None, 20)
            enemy_text = enemy_font.render(f"Enemies: {', '.join(stage.enemy_pool[:3])}...", True, (150, 150, 150))
            self.screen.blit(enemy_text, (card_x + 20, card_y + 78))

            # Boss info
            boss_text = enemy_font.render(f"Boss: {stage.boss_types[0]}", True, (255, 150, 100))
            self.screen.blit(boss_text, (card_x + 20, card_y + 98))

        # Back button
        back_button_rect = pygame.Rect(self.screen_width // 2 - 100, start_y + ((len(stages) + 1) // 2) * (card_height + card_gap) + 20, 200, 50)
        mouse_pos = pygame.mouse.get_pos()
        back_hover = back_button_rect.collidepoint(mouse_pos)

        back_color = (150, 50, 50) if back_hover else (100, 50, 50)
        pygame.draw.rect(self.screen, back_color, back_button_rect, border_radius=8)
        pygame.draw.rect(self.screen, (255, 150, 150), back_button_rect, 2, border_radius=8)

        back_text = pygame.font.Font(None, 28).render("Back", True, (255, 255, 255))
        back_text_rect = back_text.get_rect(center=back_button_rect.center)
        self.screen.blit(back_text, back_text_rect)

        return card_rects, back_button_rect

    def draw_ability_select_screen(self, abilities, selected_indices):
        """Draw ability selection screen."""
        # Background
        self.screen.fill((20, 20, 35))

        # Title
        title_font = pygame.font.Font(None, 72)
        title_text = title_font.render("SELECT 2 ABILITIES", True, (255, 255, 255))
        title_rect = title_text.get_rect(center=(self.screen_width // 2, 60))
        self.screen.blit(title_text, title_rect)

        subtitle_font = pygame.font.Font(None, 28)
        subtitle = subtitle_font.render("Choose your special hand sign abilities", True, (180, 180, 200))
        sub_rect = subtitle.get_rect(center=(self.screen_width // 2, 100))
        self.screen.blit(subtitle, sub_rect)

        # Ability cards - smaller size to fit better
        card_width = 260
        card_height = 220
        card_gap = 20
        start_x = (self.screen_width - (card_width * 2 + card_gap)) // 2
        start_y = 110

        card_rects = []

        for i, ability in enumerate(abilities):
            row = i // 2
            col = i % 2
            card_x = start_x + col * (card_width + card_gap)
            card_y = start_y + row * (card_height + card_gap)
            card_rect = pygame.Rect(card_x, card_y, card_width, card_height)
            card_rects.append(card_rect)

            # Check selection and hover
            mouse_pos = pygame.mouse.get_pos()
            is_hover = card_rect.collidepoint(mouse_pos)
            is_selected = i in selected_indices

            # Card background
            if is_selected:
                card_color = (60, 60, 100)
                border_color = ability['color']
                glow_alpha = int(100 + 50 * abs(pygame.time.get_ticks() % 2000 - 1000) / 1000)
            elif is_hover:
                card_color = (50, 50, 70)
                border_color = (200, 200, 255)
                glow_alpha = 50
            else:
                card_color = (40, 40, 50)
                border_color = (100, 100, 120)
                glow_alpha = 0

            # Glow effect
            if glow_alpha > 0:
                glow_rect = pygame.Rect(card_x - 5, card_y - 5, card_width + 10, card_height + 10)
                glow_surf = pygame.Surface((card_width + 10, card_height + 10), pygame.SRCALPHA)
                pygame.draw.rect(glow_surf, (*ability['color'], glow_alpha // 2), (0, 0, card_width + 10, card_height + 10), border_radius=15)
                self.screen.blit(glow_surf, (card_x - 5, card_y - 5))

            # Card
            pygame.draw.rect(self.screen, card_color, card_rect, border_radius=12)
            pygame.draw.rect(self.screen, border_color, card_rect, 3, border_radius=12)

            # Selection checkmark (draw a simple circle + check instead of unicode)
            if is_selected:
                check_x = card_x + card_width - 30
                check_y = card_y + 18
                # Draw checkmark as lines
                pygame.draw.line(self.screen, ability['color'], (check_x - 6, check_y), (check_x - 2, check_y + 5), 3)
                pygame.draw.line(self.screen, ability['color'], (check_x - 2, check_y + 5), (check_x + 6, check_y - 4), 3)

            # Ability icon (hand sign illustration)
            hand_icon = None
            try:
                if ability['gesture'] == 'both_fists':
                    hand_icon = pygame.image.load("sprites/abilities/hand_fist.png").convert_alpha()
                else:
                    hand_icon = pygame.image.load("sprites/abilities/hand_open.png").convert_alpha()
            except:
                pass

            if hand_icon:
                icon_scaled = pygame.transform.scale(hand_icon, (80, 80))
                icon_rect = icon_scaled.get_rect(center=(card_x + card_width // 2, card_y + 70))
                self.screen.blit(icon_scaled, icon_rect)

            # Ability name
            name_font = pygame.font.Font(None, 32)
            name_text = name_font.render(ability['name'], True, (255, 255, 255))
            name_rect = name_text.get_rect(center=(card_x + card_width // 2, card_y + 130))
            self.screen.blit(name_text, name_rect)

            # Description
            desc_font = pygame.font.Font(None, 22)
            desc_lines = ability['description'].split('\n')
            for line_idx, line in enumerate(desc_lines[:2]):
                desc_text = desc_font.render(line, True, (180, 180, 180))
                desc_rect = desc_text.get_rect(center=(card_x + card_width // 2, card_y + 160 + line_idx * 22))
                self.screen.blit(desc_text, desc_rect)

            # Hand sign instruction box - more compact
            instruction_y = card_y + 145
            box_rect = pygame.Rect(card_x + 15, instruction_y, card_width - 30, 55)
            pygame.draw.rect(self.screen, (30, 30, 40), box_rect, border_radius=6)
            pygame.draw.rect(self.screen, (80, 80, 100), box_rect, 1, border_radius=6)

            # Hand sign label
            label_font = pygame.font.Font(None, 18)
            label_text = label_font.render("Hand Sign:", True, (150, 150, 150))
            self.screen.blit(label_text, (card_x + 20, instruction_y + 4))

            # Hand gesture icons in instruction box
            small_hand_icon = None
            try:
                if ability['gesture'] == 'both_fists':
                    small_hand_icon = pygame.image.load("sprites/abilities/hand_fist.png").convert_alpha()
                elif ability['gesture'] == 'both_point':
                    small_hand_icon = pygame.image.load("sprites/abilities/hand_point.png").convert_alpha()
                else:
                    small_hand_icon = pygame.image.load("sprites/abilities/hand_open.png").convert_alpha()
            except:
                pass

            if small_hand_icon:
                # Left hand
                small_icon1 = pygame.transform.scale(small_hand_icon, (24, 24))
                self.screen.blit(small_icon1, (card_x + 25, instruction_y + 22))

                # Plus sign
                plus_text = label_font.render("+", True, (200, 200, 200))
                self.screen.blit(plus_text, (card_x + card_width // 2 - 5, instruction_y + 25))

                # Right hand
                small_icon2 = pygame.transform.scale(small_hand_icon, (24, 24))
                self.screen.blit(small_icon2, (card_x + card_width - 49, instruction_y + 22))

            # Gesture name
            gesture_names = {
                'both_fists': 'Both Fists',
                'both_open': 'Both Palms',
                'both_point': 'Both Point',
                'fist_and_open': 'Fist + Palm',
            }
            gesture_name = gesture_names.get(ability['gesture'], 'Unknown')
            gesture_font = pygame.font.Font(None, 16)
            gesture_text = gesture_font.render(gesture_name, True, (200, 200, 200))
            gesture_rect = gesture_text.get_rect(center=(card_x + card_width // 2, instruction_y + 42))
            self.screen.blit(gesture_text, gesture_rect)

            # Cooldown - moved lower
            cd_font = pygame.font.Font(None, 18)
            cd_text = cd_font.render(f"Cooldown: {ability['cooldown']}s", True, (150, 150, 100))
            cd_rect = cd_text.get_rect(center=(card_x + card_width // 2, card_y + card_height - 10))
            self.screen.blit(cd_text, cd_rect)

        # Calculate layout for buttons (after all cards)
        num_cards = len(abilities)
        num_rows = (num_cards + 1) // 2
        buttons_y = start_y + num_rows * (card_height + card_gap) + 40

        # Confirm button - centered at bottom
        confirm_rect = pygame.Rect(self.screen_width // 2 - 100, buttons_y, 200, 50)
        mouse_pos = pygame.mouse.get_pos()
        confirm_hover = confirm_rect.collidepoint(mouse_pos)

        confirm_color = (50, 180, 50) if confirm_hover else (40, 120, 40)
        pygame.draw.rect(self.screen, confirm_color, confirm_rect, border_radius=10)
        pygame.draw.rect(self.screen, (100, 255, 100), confirm_rect, 2, border_radius=10)

        confirm_text = pygame.font.Font(None, 32).render("CONFIRM", True, (255, 255, 255))
        confirm_text_rect = confirm_text.get_rect(center=confirm_rect.center)
        self.screen.blit(confirm_text, confirm_text_rect)

        # Back button - below confirm
        back_rect = pygame.Rect(self.screen_width // 2 - 80, buttons_y + 65, 160, 40)
        back_hover = back_rect.collidepoint(mouse_pos)

        back_color = (150, 50, 50) if back_hover else (100, 40, 40)
        pygame.draw.rect(self.screen, back_color, back_rect, border_radius=8)
        pygame.draw.rect(self.screen, (255, 150, 150), back_rect, 2, border_radius=8)

        back_text = pygame.font.Font(None, 26).render("Back", True, (255, 255, 255))
        back_text_rect = back_text.get_rect(center=back_rect.center)
        self.screen.blit(back_text, back_text_rect)

        return card_rects, confirm_rect, back_rect

    def draw_skip_boss_button(self, screen):
        """Draw skip boss button (top-right corner when boss is alive)."""
        btn_width = 140
        btn_height = 40
        btn_x = self.screen_width - btn_width - 20
        btn_y = 340  # Moved down from 270 to avoid overlapping with Gesture text
        
        mouse_pos = pygame.mouse.get_pos()
        is_hover = btn_x <= mouse_pos[0] <= btn_x + btn_width and btn_y <= mouse_pos[1] <= btn_y + btn_height
        
        # Button background
        if is_hover:
            pygame.draw.rect(screen, (200, 50, 50), (btn_x, btn_y, btn_width, btn_height), border_radius=8)
            pygame.draw.rect(screen, (255, 150, 150), (btn_x, btn_y, btn_width, btn_height), 2, border_radius=8)
        else:
            pygame.draw.rect(screen, (150, 40, 40), (btn_x, btn_y, btn_width, btn_height), border_radius=8)
            pygame.draw.rect(screen, (200, 100, 100), (btn_x, btn_y, btn_width, btn_height), 2, border_radius=8)
        
        # Button text
        font = pygame.font.Font(None, 24)
        text = font.render("Skip Boss", True, (255, 255, 255))
        text_rect = text.get_rect(center=(btn_x + btn_width // 2, btn_y + btn_height // 2))
        screen.blit(text, text_rect)
        
        return pygame.Rect(btn_x, btn_y, btn_width, btn_height)

    def draw_skip_to_boss_button(self, screen):
        """Draw skip to boss button (top-right corner before boss spawns)."""
        btn_width = 160
        btn_height = 40
        btn_x = self.screen_width - btn_width - 20
        btn_y = 340  # Moved down from 270 to avoid overlapping with Gesture text
        
        mouse_pos = pygame.mouse.get_pos()
        is_hover = btn_x <= mouse_pos[0] <= btn_x + btn_width and btn_y <= mouse_pos[1] <= btn_y + btn_height
        
        # Button background (purple/orange for time skip)
        if is_hover:
            pygame.draw.rect(screen, (200, 150, 50), (btn_x, btn_y, btn_width, btn_height), border_radius=8)
            pygame.draw.rect(screen, (255, 220, 100), (btn_x, btn_y, btn_width, btn_height), 2, border_radius=8)
        else:
            pygame.draw.rect(screen, (150, 100, 40), (btn_x, btn_y, btn_width, btn_height), border_radius=8)
            pygame.draw.rect(screen, (200, 150, 80), (btn_x, btn_y, btn_width, btn_height), 2, border_radius=8)
        
        # Button text
        font = pygame.font.Font(None, 22)
        text = font.render("Skip to Boss", True, (255, 255, 255))
        text_rect = text.get_rect(center=(btn_x + btn_width // 2, btn_y + btn_height // 2))
        screen.blit(text, text_rect)
        
        return pygame.Rect(btn_x, btn_y, btn_width, btn_height)

    def draw_stage_clear_screen(self, score, survival_time, kills, level):
        """Draw stage clear/victory screen after boss defeat."""
        # Semi-transparent overlay
        overlay = pygame.Surface((self.screen_width, self.screen_height))
        overlay.set_alpha(200)
        overlay.fill((0, 20, 0))  # Dark green tint for victory
        self.screen.blit(overlay, (0, 0))

        # Victory animation timer
        anim_time = pygame.time.get_ticks() / 1000.0

        # Title with glow
        title_font = pygame.font.Font(None, 96)
        glow_alpha = int(100 + 80 * abs(pygame.time.get_ticks() % 3000 - 1500) / 1500)
        
        # Title shadow
        title_text = title_font.render("STAGE CLEARED!", True, (0, 0, 0))
        title_rect = title_text.get_rect(center=(self.screen_width // 2, 100))
        self.screen.blit(title_text, (title_rect.x + 3, title_rect.y + 3))
        
        # Main title
        title_text = title_font.render("STAGE CLEARED!", True, (100, 255, 100))
        title_rect = title_text.get_rect(center=(self.screen_width // 2, 100))
        self.screen.blit(title_text, title_rect)

        # Subtitle
        subtitle_font = pygame.font.Font(None, 32)
        subtitle = subtitle_font.render("Boss Defeated!", True, (200, 255, 200))
        sub_rect = subtitle.get_rect(center=(self.screen_width // 2, 150))
        self.screen.blit(subtitle, sub_rect)

        # Stats box
        box_width = 400
        box_height = 200
        box_x = (self.screen_width - box_width) // 2
        box_y = 180
        
        # Box background
        pygame.draw.rect(self.screen, (20, 40, 20), (box_x, box_y, box_width, box_height), border_radius=15)
        pygame.draw.rect(self.screen, (100, 200, 100), (box_x, box_y, box_width, box_height), 3, border_radius=15)

        # Stats
        stats_font = pygame.font.Font(None, 28)
        minutes = int(survival_time) // 60
        seconds = int(survival_time) % 60
        
        stats = [
            ("Score", f"{score}", (255, 255, 255)),
            ("Time", f"{minutes:02d}:{seconds:02d}", (200, 200, 255)),
            ("Kills", f"{kills}", (255, 100, 100)),
            ("Level", f"{level}", (255, 255, 100)),
        ]

        for i, (label, value, color) in enumerate(stats):
            y_pos = box_y + 30 + i * 35
            
            # Label
            label_text = stats_font.render(f"{label}:", True, (150, 150, 150))
            self.screen.blit(label_text, (box_x + 30, y_pos))
            
            # Value
            value_text = stats_font.render(value, True, color)
            value_rect = value_text.get_rect(center=(box_x + box_width - 80, y_pos + 14))
            self.screen.blit(value_text, value_rect)

        # Buttons
        btn_width = 180
        btn_height = 55
        btn_gap = 30
        buttons_y = box_y + box_height + 40
        total_btn_width = btn_width * 2 + btn_gap
        start_btn_x = (self.screen_width - total_btn_width) // 2

        mouse_pos = pygame.mouse.get_pos()

        # Next Stage button
        next_rect = pygame.Rect(start_btn_x, buttons_y, btn_width, btn_height)
        next_hover = next_rect.collidepoint(mouse_pos)
        
        if next_hover:
            pygame.draw.rect(self.screen, (60, 180, 60), next_rect, border_radius=10)
            pygame.draw.rect(self.screen, (150, 255, 150), next_rect, 3, border_radius=10)
        else:
            pygame.draw.rect(self.screen, (40, 120, 40), next_rect, border_radius=10)
            pygame.draw.rect(self.screen, (100, 200, 100), next_rect, 2, border_radius=10)

        next_text = pygame.font.Font(None, 32).render("Next Stage", True, (255, 255, 255))
        next_text_rect = next_text.get_rect(center=next_rect.center)
        self.screen.blit(next_text, next_text_rect)

        # Menu button
        menu_rect = pygame.Rect(start_btn_x + btn_width + btn_gap, buttons_y, btn_width, btn_height)
        menu_hover = menu_rect.collidepoint(mouse_pos)
        
        if menu_hover:
            pygame.draw.rect(self.screen, (180, 60, 60), menu_rect, border_radius=10)
            pygame.draw.rect(self.screen, (255, 150, 150), menu_rect, 3, border_radius=10)
        else:
            pygame.draw.rect(self.screen, (120, 40, 40), menu_rect, border_radius=10)
            pygame.draw.rect(self.screen, (200, 100, 100), menu_rect, 2, border_radius=10)

        menu_text = pygame.font.Font(None, 32).render("Menu", True, (255, 255, 255))
        menu_text_rect = menu_text.get_rect(center=menu_rect.center)
        self.screen.blit(menu_text, menu_text_rect)

        return next_rect, menu_rect
