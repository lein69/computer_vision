"""
Generate pixel art sprites for Bosses.
Saves to sprites/bosses/ directory.
"""
import os
import pygame
import math

def _surface(width, height):
    return pygame.Surface((width, height), pygame.SRCALPHA)

def _draw_outline_rect(sheet, color, rect, outline=(20, 18, 24)):
    pygame.draw.rect(sheet, color, rect)
    pygame.draw.rect(sheet, outline, rect, 2)

def create_boss_skeleton_king(size=100):
    sheet = _surface(size * 4, size)
    bone = (240, 240, 220)
    gold = (255, 215, 0)
    outline = (30, 30, 30)
    
    for frame in range(4):
        ox = frame * size
        bob = math.sin(frame * math.pi / 2) * 4
        
        # Cloak
        pygame.draw.polygon(sheet, (80, 20, 20), [(ox+20, 90), (ox+80, 90), (ox+50, 40+bob)])
        # Body
        pygame.draw.rect(sheet, bone, (ox+35, 40+bob, 30, 45))
        # Head
        pygame.draw.circle(sheet, bone, (ox+50, 30+bob), 20)
        # Crown
        pygame.draw.polygon(sheet, gold, [(ox+35, 15+bob), (ox+40, 5+bob), (ox+50, 15+bob), (ox+60, 5+bob), (ox+65, 15+bob)])
        # Eyes (Glow)
        pygame.draw.circle(sheet, (255, 0, 0), (ox+43, 30+bob), 3)
        pygame.draw.circle(sheet, (255, 0, 0), (ox+57, 30+bob), 3)
        # Outlines
        pygame.draw.circle(sheet, outline, (ox+50, 30+bob), 20, 2)
    return sheet

def create_boss_vampire_lord(size=90):
    sheet = _surface(size * 4, size)
    suit = (40, 10, 50)
    skin = (230, 200, 190)
    
    for frame in range(4):
        ox = frame * size
        bob = math.sin(frame * math.pi / 2) * 3
        
        # Large Cape
        pygame.draw.polygon(sheet, (120, 10, 20), [(ox+10, 85), (ox+80, 85), (ox+50, 20+bob)])
        # Suit
        pygame.draw.rect(sheet, suit, (ox+35, 35+bob, 30, 50))
        # Head
        pygame.draw.ellipse(sheet, skin, (ox+38, 10+bob, 24, 28))
        # High collar
        pygame.draw.polygon(sheet, suit, [(ox+30, 35+bob), (ox+40, 25+bob), (ox+50, 35+bob)])
        pygame.draw.polygon(sheet, suit, [(ox+70, 35+bob), (ox+60, 25+bob), (ox+50, 35+bob)])
    return sheet

def create_boss_demon(size=110):
    sheet = _surface(size * 4, size)
    red = (200, 30, 30)
    horn = (50, 20, 10)
    
    for frame in range(4):
        ox = frame * size
        # Wings
        pygame.draw.polygon(sheet, (40, 10, 10), [(ox+10, 50), (ox+50, 40), (ox+30, 10)])
        pygame.draw.polygon(sheet, (40, 10, 10), [(ox+100, 50), (ox+60, 40), (ox+80, 10)])
        # Body
        pygame.draw.ellipse(sheet, red, (ox+30, 30, 50, 70))
        # Horns
        pygame.draw.arc(sheet, horn, (ox+35, 10, 15, 30), 0, 3.14, 3)
        pygame.draw.arc(sheet, horn, (ox+60, 10, 15, 30), 0, 3.14, 3)
    return sheet

def create_boss_golem(size=120):
    sheet = _surface(size * 4, size)
    stone = (100, 100, 105)
    
    for frame in range(4):
        ox = frame * size
        # Legs
        pygame.draw.rect(sheet, (70, 70, 75), (ox+30, 80, 20, 30))
        pygame.draw.rect(sheet, (70, 70, 75), (ox+70, 80, 20, 30))
        # Massive Body
        pygame.draw.rect(sheet, stone, (ox+20, 30, 80, 60), border_radius=5)
        # Head (Small)
        pygame.draw.rect(sheet, stone, (ox+50, 15, 20, 20))
        # Glow Eyes
        pygame.draw.rect(sheet, (0, 255, 255), (ox+53, 22, 4, 3))
        pygame.draw.rect(sheet, (0, 255, 255), (ox+63, 22, 4, 3))
    return sheet

def create_boss_reaper(size=80):
    sheet = _surface(size * 4, size)
    cloak = (20, 20, 25)
    
    for frame in range(4):
        ox = frame * size
        bob = math.sin(frame * math.pi / 2) * 5
        # Scythe Blade
        pygame.draw.arc(sheet, (180, 180, 190), (ox+50, 10+bob, 40, 40), 0, 1.5, 4)
        # Scythe Handle
        pygame.draw.line(sheet, (80, 50, 30), (ox+60, 10+bob), (ox+20, 80+bob), 3)
        # Hooded Body
        pygame.draw.polygon(sheet, cloak, [(ox+30, 80+bob), (ox+70, 80+bob), (ox+50, 20+bob)])
        # Face Void
        pygame.draw.ellipse(sheet, (0, 0, 0), (ox+44, 35+bob, 12, 15))
        # Glowing Eyes
        pygame.draw.circle(sheet, (255, 255, 255), (ox+47, 40+bob), 1)
        pygame.draw.circle(sheet, (255, 255, 255), (ox+53, 40+bob), 1)
    return sheet

def main():
    pygame.init()
    
    # Xác định đường dẫn tương đối từ tools/ ra ngoài sprites/
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    boss_dir = os.path.join(base_dir, "sprites", "bosses")
    os.makedirs(boss_dir, exist_ok=True)

    bosses = {
        "boss_skeleton_king.png": create_boss_skeleton_king,
        "boss_vampire_lord.png": create_boss_vampire_lord,
        "boss_demon.png": create_boss_demon,
        "boss_golem.png": create_boss_golem,
        "boss_reaper.png": create_boss_reaper
    }

    print(f"Generating boss sprites in: {boss_dir}")
    for filename, creator in bosses.items():
        surf = creator()
        pygame.image.save(surf, os.path.join(boss_dir, filename))
        print(f"  ✓ Created {filename}")

    pygame.quit()

if __name__ == "__main__":
    main()