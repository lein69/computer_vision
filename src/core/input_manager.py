"""
Input Manager - Handles keyboard, mouse, and hand gesture input.
"""

import pygame


class InputManager:
    """
    Manages all input sources: keyboard, mouse, and hand gestures.
    """
    
    def __init__(self):
        self.keys_pressed = {}
        self.mouse_pos = (0, 0)
        self.mouse_clicked = False
        self.gesture_data = {"gesture": "none", "position": None, "finger_count": 0}
        
        # Keyboard movement
        self.movement_vector = (0, 0)
        self.wasd_movement = (0, 0)
        
        # Gesture cooldowns
        self.pause_cooldown = 0
        
    def update(self, dt):
        """Update input state."""
        # Update WASD movement
        dx, dy = 0, 0
        if self.keys_pressed.get(pygame.K_w) or self.keys_pressed.get(pygame.K_UP):
            dy = -1
        if self.keys_pressed.get(pygame.K_s) or self.keys_pressed.get(pygame.K_DOWN):
            dy = 1
        if self.keys_pressed.get(pygame.K_a) or self.keys_pressed.get(pygame.K_LEFT):
            dx = -1
        if self.keys_pressed.get(pygame.K_d) or self.keys_pressed.get(pygame.K_RIGHT):
            dx = 1
        
        # Normalize diagonal movement
        if dx != 0 and dy != 0:
            magnitude = (dx**2 + dy**2) ** 0.5
            dx /= magnitude
            dy /= magnitude
        
        self.wasd_movement = (dx, dy)
        
        # Update cooldowns
        if self.pause_cooldown > 0:
            self.pause_cooldown -= dt
    
    def get_movement_vector(self):
        """
        Get combined movement from WASD and hand gestures.
        WASD takes priority if both are active.
        """
        # If WASD is active, use it
        if self.wasd_movement != (0, 0):
            return self.wasd_movement

        # Otherwise use gesture
        if self.gesture_data["gesture"] == "move" and self.gesture_data["position"]:
            # Hand position is normalized (0-1) in camera frame
            # Calculate direction relative to center of frame (0.5, 0.5)
            hand_x, hand_y = self.gesture_data["position"]
            
            # Direction from center
            dx = hand_x - 0.5
            dy = hand_y - 0.5
            
            # Dead zone - ignore small movements
            if abs(dx) < 0.1 and abs(dy) < 0.1:
                return (0, 0)
            
            # Normalize vector
            magnitude = (dx**2 + dy**2) ** 0.5
            if magnitude > 0:
                dx /= magnitude
                dy /= magnitude
            
            return (dx, dy)

        return (0, 0)
    
    def handle_event(self, event):
        """
        Handle a pygame event.
        Returns action string if special action triggered.
        """
        action = None
        
        if event.type == pygame.KEYDOWN:
            self.keys_pressed[event.key] = True
            
            # Global actions
            if event.key == pygame.K_ESCAPE:
                action = 'quit'
            elif event.key == pygame.K_p:
                action = 'pause'
            elif event.key == pygame.K_c:
                action = 'toggle_camera'
            elif event.key == pygame.K_r:
                action = 'restart'
            elif event.key == pygame.K_1:
                action = 'select_1'
            elif event.key == pygame.K_2:
                action = 'select_2'
            elif event.key == pygame.K_3:
                action = 'select_3'
            elif event.key == pygame.K_q:
                action = 'ability_1'
            elif event.key == pygame.K_e:
                action = 'ability_2'
                
        elif event.type == pygame.KEYUP:
            self.keys_pressed[event.key] = False
            
        elif event.type == pygame.MOUSEMOTION:
            self.mouse_pos = event.pos
            
        elif event.type == pygame.MOUSEBUTTONDOWN:
            self.mouse_clicked = True
            self.mouse_pos = event.pos
            action = 'mouse_click'
            
        elif event.type == pygame.MOUSEBUTTONUP:
            self.mouse_clicked = False
            
        return action
    
    def process_gesture(self, gesture_data):
        """Process hand gesture data from hand detector."""
        self.gesture_data = gesture_data
        
        # Process pause gesture
        if gesture_data["gesture"] == "pause":
            if self.pause_cooldown <= 0:
                self.pause_cooldown = 2.0
                return 'pause'
        
        return None
    
    def reset(self):
        """Reset input state."""
        self.keys_pressed = {}
        self.mouse_pos = (0, 0)
        self.mouse_clicked = False
        self.gesture_data = {"gesture": "none", "position": None, "finger_count": 0}
        self.movement_vector = (0, 0)
        self.wasd_movement = (0, 0)
        self.pause_cooldown = 0
