"""
Generate hand sign illustrations for abilities.
"""
import os
import pygame


def _surface(width, height):
    return pygame.Surface((width, height), pygame.SRCALPHA)


def draw_fist_hand(size=80):
    """Draw a fist hand icon - pixel art style."""
    surf = _surface(size, size)
    
    # Colors
    skin = (240, 200, 160)
    skin_shadow = (200, 160, 120)
    outline = (140, 110, 80)
    
    cx, cy = size // 2, size // 2
    
    # Palm (rounded rectangle)
    pygame.draw.rect(surf, skin, (cx - 15, cy - 10, 30, 25), border_radius=5)
    pygame.draw.rect(surf, outline, (cx - 15, cy - 10, 30, 25), 2, border_radius=5)
    
    # Fingers (curled into fist) - top of hand
    for i in range(4):
        fx = cx - 12 + i * 8
        pygame.draw.rect(surf, skin_shadow, (fx, cy - 16, 6, 8), border_radius=2)
        pygame.draw.rect(surf, outline, (fx, cy - 16, 6, 8), 1, border_radius=2)
    
    # Thumb (wrapped around)
    pygame.draw.ellipse(surf, skin_shadow, (cx + 12, cy - 5, 8, 10))
    pygame.draw.ellipse(surf, outline, (cx + 12, cy - 5, 8, 10), 1)
    
    # Knuckle highlights
    for i in range(4):
        fx = cx - 11 + i * 8
        pygame.draw.rect(surf, (255, 230, 200), (fx + 1, cy - 15, 4, 2))

    return surf


def draw_open_hand(size=80):
    """Draw an open palm hand icon - pixel art style."""
    surf = _surface(size, size)
    
    # Colors
    skin = (240, 200, 160)
    skin_shadow = (200, 160, 120)
    outline = (140, 110, 80)
    
    cx, cy = size // 2, size // 2
    
    # Palm
    pygame.draw.ellipse(surf, skin, (cx - 15, cy - 8, 30, 28))
    pygame.draw.ellipse(surf, outline, (cx - 15, cy - 8, 30, 28), 2)
    
    # Fingers (extended upward)
    finger_positions = [
        (cx - 12, cy - 28, 5, 18),  # Pinky
        (cx - 6, cy - 32, 5, 22),   # Ring
        (cx, cy - 34, 5, 24),       # Middle (longest)
        (cx + 6, cy - 30, 5, 20),   # Index
    ]
    
    for fx, fy, fw, fh in finger_positions:
        pygame.draw.rect(surf, skin, (fx, fy, fw, fh), border_radius=2)
        pygame.draw.rect(surf, outline, (fx, fy, fw, fh), 1, border_radius=2)
        # Highlight
        pygame.draw.rect(surf, (255, 230, 200), (fx + 1, fy + 1, fw - 2, 3))
    
    # Thumb (extended to side)
    pygame.draw.ellipse(surf, skin, (cx - 24, cy - 2, 10, 14))
    pygame.draw.ellipse(surf, outline, (cx - 24, cy - 2, 10, 14), 1)
    
    # Palm lines (subtle)
    pygame.draw.line(surf, skin_shadow, (cx - 8, cy + 2), (cx + 8, cy + 2), 1)
    pygame.draw.line(surf, skin_shadow, (cx - 6, cy + 8), (cx + 6, cy + 8), 1)

    return surf


def draw_pointing_hand(size=80):
    """Draw a pointing hand icon (index finger extended)."""
    surf = _surface(size, size)
    
    # Colors
    skin = (240, 200, 160)
    skin_shadow = (200, 160, 120)
    outline = (140, 110, 80)
    
    cx, cy = size // 2, size // 2
    
    # Palm
    pygame.draw.ellipse(surf, skin, (cx - 15, cy - 5, 30, 28))
    pygame.draw.ellipse(surf, outline, (cx - 15, cy - 5, 30, 28), 2)
    
    # Index finger (pointing up)
    pygame.draw.rect(surf, skin, (cx - 3, cy - 35, 6, 28), border_radius=2)
    pygame.draw.rect(surf, outline, (cx - 3, cy - 35, 6, 28), 1, border_radius=2)
    pygame.draw.rect(surf, (255, 230, 200), (cx - 2, cy - 34, 4, 4))
    
    # Other fingers (curled)
    for i in range(3):
        fx = cx - 10 + i * 7
        pygame.draw.rect(surf, skin_shadow, (fx, cy - 12, 5, 8), border_radius=2)
        pygame.draw.rect(surf, outline, (fx, cy - 12, 5, 8), 1, border_radius=2)
    
    # Thumb (to side)
    pygame.draw.ellipse(surf, skin_shadow, (cx - 22, cy, 10, 12))
    pygame.draw.ellipse(surf, outline, (cx - 22, cy, 10, 12), 1)
    
    # Palm lines
    pygame.draw.line(surf, skin_shadow, (cx - 8, cy + 5), (cx + 8, cy + 5), 1)

    return surf


def generate_ability_icons():
    """Generate ability hand sign illustrations."""
    sprites_dir = os.path.join("sprites", "abilities")
    os.makedirs(sprites_dir, exist_ok=True)

    # Draw fist hand
    fist_surf = draw_fist_hand(80)
    pygame.image.save(fist_surf, os.path.join(sprites_dir, "hand_fist.png"))
    print("  ✓ hand_fist.png")

    # Draw open hand
    open_surf = draw_open_hand(80)
    pygame.image.save(open_surf, os.path.join(sprites_dir, "hand_open.png"))
    print("  ✓ hand_open.png")

    # Draw pointing hand (for Domain Expansion)
    point_surf = draw_pointing_hand(80)
    pygame.image.save(point_surf, os.path.join(sprites_dir, "hand_point.png"))
    print("  ✓ hand_point.png")

    print(f"\n✅ Ability icons saved to {os.path.abspath(sprites_dir)}")


if __name__ == "__main__":
    pygame.init()
    print("Generating ability hand sign icons...")
    generate_ability_icons()
    pygame.quit()
