"""
Generate boss sprites for all 5 boss types.
"""
import os
import pygame


def _surface(width, height):
    return pygame.Surface((width, height), pygame.SRCALPHA)


def _draw_outline_rect(sheet, color, rect, outline=(20, 18, 24)):
    pygame.draw.rect(sheet, color, rect)
    pygame.draw.rect(sheet, outline, rect, 1)


def create_boss_skeleton_king(width=60, height=70, frames=4):
    """Skeleton King - White bones, crown"""
    sheet = _surface(width * frames, height)
    bone = (240, 240, 230)
    bone_dark = (180, 180, 170)
    outline = (60, 60, 50)
    gold = (220, 180, 50)
    eye = (255, 50, 50)

    for frame in range(frames):
        ox = frame * width
        sway = -2 if frame in (0, 2) else 2
        bob = 0 if frame in (0, 2) else 1

        # Crown
        pygame.draw.rect(sheet, gold, (ox + 15, 0 + bob, 30, 6))
        pygame.draw.polygon(sheet, gold, [
            (ox + 18, 0 + bob), (ox + 20, -4 + bob), (ox + 23, 0 + bob)
        ])
        pygame.draw.polygon(sheet, gold, [
            (ox + 27, 0 + bob), (ox + 30, -5 + bob), (ox + 33, 0 + bob)
        ])
        pygame.draw.polygon(sheet, gold, [
            (ox + 36, 0 + bob), (ox + 38, -4 + bob), (ox + 41, 0 + bob)
        ])

        # Skull
        pygame.draw.ellipse(sheet, bone, (ox + 15, 5 + bob, 30, 24))
        pygame.draw.ellipse(sheet, outline, (ox + 15, 5 + bob, 30, 24), 2)

        # Eyes
        pygame.draw.rect(sheet, (40, 35, 30), (ox + 20, 12 + bob, 6, 8))
        pygame.draw.rect(sheet, (40, 35, 30), (ox + 34, 12 + bob, 6, 8))
        pygame.draw.rect(sheet, eye, (ox + 21, 14 + bob, 4, 4))
        pygame.draw.rect(sheet, eye, (ox + 35, 14 + bob, 4, 4))

        # Ribs
        for rib in range(3):
            y = 30 + rib * 5 + bob
            pygame.draw.rect(sheet, bone, (ox + 18, y, 24, 3))
            pygame.draw.rect(sheet, outline, (ox + 18, y, 24, 3), 1)

        # Spine
        pygame.draw.rect(sheet, bone_dark, (ox + 28, 29 + bob, 4, 20))

        # Legs
        pygame.draw.rect(sheet, bone, (ox + 18 + sway, 46, 8, 20))
        pygame.draw.rect(sheet, bone, (ox + 34 - sway, 46, 8, 20))

        # Arms with sword
        pygame.draw.rect(sheet, bone, (ox + 6 + sway, 30 + bob, 8, 16))
        pygame.draw.rect(sheet, bone, (ox + 46 - sway, 30 + bob, 8, 16))
        # Sword
        pygame.draw.rect(sheet, (200, 200, 220), (ox + 48 - sway, 20 + bob, 4, 20))
        pygame.draw.rect(sheet, gold, (ox + 46 - sway, 18 + bob, 8, 4))

    return sheet


def create_boss_vampire_lord(width=60, height=70, frames=4):
    """Vampire Lord - Purple cape, red eyes"""
    sheet = _surface(width * frames, height)
    cape = (120, 20, 40)
    armor = (60, 30, 70)
    skin = (220, 200, 190)
    hair = (30, 20, 25)
    gold = (220, 180, 60)
    eye = (255, 50, 50)
    outline = (30, 20, 40)

    for frame in range(frames):
        ox = frame * width
        sway = -2 if frame in (0, 2) else 2
        bob = 0 if frame in (0, 2) else 1

        # Cape (large)
        pygame.draw.polygon(sheet, cape, [
            (ox + 10, 14 + bob), (ox + 50, 14 + bob),
            (ox + 54 + sway, 60), (ox + 30, 55), (ox + 6 - sway, 60)
        ])

        # Armor body
        pygame.draw.rect(sheet, armor, (ox + 15, 20 + bob, 30, 30))
        pygame.draw.rect(sheet, outline, (ox + 15, 20 + bob, 30, 30), 2)
        pygame.draw.rect(sheet, gold, (ox + 28, 22 + bob, 4, 20))

        # Head
        pygame.draw.ellipse(sheet, skin, (ox + 18, 4 + bob, 24, 16))
        pygame.draw.ellipse(sheet, outline, (ox + 18, 4 + bob, 24, 16), 2)
        pygame.draw.rect(sheet, hair, (ox + 17, 2 + bob, 26, 8))

        # Eyes
        pygame.draw.rect(sheet, eye, (ox + 23, 9 + bob, 5, 4))
        pygame.draw.rect(sheet, eye, (ox + 32, 9 + bob, 5, 4))

        # Legs
        pygame.draw.rect(sheet, armor, (ox + 18 + sway, 50, 10, 16))
        pygame.draw.rect(sheet, armor, (ox + 32 - sway, 50, 10, 16))

    return sheet


def create_boss_demon(width=70, height=75, frames=4):
    """Demon - Red skin, horns, fire aura"""
    sheet = _surface(width * frames, height)
    skin = (200, 80, 50)
    skin_dark = (150, 60, 40)
    horn = (60, 40, 30)
    eye = (255, 255, 0)
    fire = (255, 150, 50)
    outline = (80, 30, 20)

    for frame in range(frames):
        ox = frame * width
        sway = -2 if frame in (0, 2) else 2
        bob = 0 if frame in (0, 2) else 1

        # Fire aura particles
        for i in range(6):
            fx = ox + 10 + (i % 3) * 20
            fy = 50 + (i // 3) * 10 + bob
            pygame.draw.circle(sheet, fire, (fx, fy), 3)

        # Horns
        pygame.draw.polygon(sheet, horn, [(ox + 15, 8 + bob), (ox + 12, -4 + bob), (ox + 20, 4 + bob)])
        pygame.draw.polygon(sheet, horn, [(ox + 55, 8 + bob), (ox + 58, -4 + bob), (ox + 50, 4 + bob)])

        # Head
        pygame.draw.ellipse(sheet, skin, (ox + 18, 6 + bob, 34, 22))
        pygame.draw.ellipse(sheet, outline, (ox + 18, 6 + bob, 34, 22), 2)

        # Eyes
        pygame.draw.rect(sheet, eye, (ox + 25, 12 + bob, 6, 5))
        pygame.draw.rect(sheet, eye, (ox + 39, 12 + bob, 6, 5))

        # Body (muscular)
        pygame.draw.rect(sheet, skin, (ox + 18, 28 + bob, 34, 28))
        pygame.draw.rect(sheet, outline, (ox + 18, 28 + bob, 34, 28), 2)

        # Arms
        pygame.draw.rect(sheet, skin, (ox + 8 + sway, 30 + bob, 10, 22))
        pygame.draw.rect(sheet, skin, (ox + 52 - sway, 30 + bob, 10, 22))

        # Legs
        pygame.draw.rect(sheet, skin_dark, (ox + 20 + sway, 56, 12, 16))
        pygame.draw.rect(sheet, skin_dark, (ox + 38 - sway, 56, 12, 16))

    return sheet


def create_boss_golem(width=80, height=85, frames=4):
    """Golem - Stone gray, blocky"""
    sheet = _surface(width * frames, height)
    stone = (120, 120, 130)
    stone_light = (150, 150, 160)
    stone_dark = (80, 80, 90)
    eye = (255, 100, 50)
    outline = (50, 50, 60)

    for frame in range(frames):
        ox = frame * width
        sway = -3 if frame in (0, 2) else 3
        bob = 0 if frame in (0, 2) else 1

        # Head (blocky)
        pygame.draw.rect(sheet, stone, (ox + 22, 4 + bob, 36, 28))
        pygame.draw.rect(sheet, outline, (ox + 22, 4 + bob, 36, 28), 2)

        # Eyes
        pygame.draw.rect(sheet, eye, (ox + 28, 12 + bob, 8, 6))
        pygame.draw.rect(sheet, eye, (ox + 44, 12 + bob, 8, 6))

        # Body (massive block)
        pygame.draw.rect(sheet, stone, (ox + 18, 32 + bob, 44, 36))
        pygame.draw.rect(sheet, outline, (ox + 18, 32 + bob, 44, 36), 2)

        # Stone cracks
        pygame.draw.line(sheet, stone_dark, (ox + 22, 40 + bob), (ox + 32, 50 + bob), 2)
        pygame.draw.line(sheet, stone_dark, (ox + 48, 38 + bob), (ox + 55, 48 + bob), 2)

        # Arms (huge fists)
        pygame.draw.rect(sheet, stone_light, (ox + 6 + sway, 34 + bob, 12, 28))
        pygame.draw.rect(sheet, stone_light, (ox + 62 - sway, 34 + bob, 12, 28))

        # Legs (massive)
        pygame.draw.rect(sheet, stone_dark, (ox + 22 + sway, 68, 14, 14))
        pygame.draw.rect(sheet, stone_dark, (ox + 44 - sway, 68, 14, 14))

    return sheet


def create_boss_reaper(width=65, height=75, frames=4):
    """Reaper - Dark cloak, scythe, fast"""
    sheet = _surface(width * frames, height)
    cloak = (40, 40, 60)
    cloak_dark = (30, 30, 50)
    bone = (220, 220, 210)
    eye = (100, 255, 100)
    scythe = (180, 180, 200)
    outline = (20, 20, 30)

    for frame in range(frames):
        ox = frame * width
        sway = -3 if frame in (0, 2) else 3
        bob = 0 if frame in (0, 2) else 1

        # Cloak (flowing)
        pygame.draw.polygon(sheet, cloak, [
            (ox + 15, 20 + bob), (ox + 50, 20 + bob),
            (ox + 54 + sway, 65), (ox + 32, 60), (ox + 11 - sway, 65)
        ])
        pygame.draw.polygon(sheet, outline, [
            (ox + 15, 20 + bob), (ox + 50, 20 + bob),
            (ox + 54 + sway, 65), (ox + 32, 60), (ox + 11 - sway, 65)
        ], 2)

        # Hood
        pygame.draw.ellipse(sheet, cloak_dark, (ox + 20, 6 + bob, 25, 18))
        pygame.draw.ellipse(sheet, outline, (ox + 20, 6 + bob, 25, 18), 2)

        # Eyes (glowing green)
        pygame.draw.rect(sheet, eye, (ox + 26, 12 + bob, 4, 4))
        pygame.draw.rect(sheet, eye, (ox + 35, 12 + bob, 4, 4))

        # Scythe
        pygame.draw.line(sheet, (100, 80, 60), (ox + 55, 10 + bob), (ox + 55, 65), 4)
        pygame.draw.arc(sheet, scythe, (ox + 45, 5 + bob, 20, 20), -1.5, 1.5, 4)

        # Legs (shadowy)
        pygame.draw.rect(sheet, cloak_dark, (ox + 22 + sway, 60, 8, 12))
        pygame.draw.rect(sheet, cloak_dark, (ox + 35 - sway, 60, 8, 12))

    return sheet


def main():
    pygame.init()

    bosses = {
        "skeleton_king": create_boss_skeleton_king,
        "vampire_lord": create_boss_vampire_lord,
        "demon": create_boss_demon,
        "golem": create_boss_golem,
        "reaper": create_boss_reaper,
    }

    sprites_dir = "sprites/bosses"

    # Create directory if it doesn't exist
    os.makedirs(sprites_dir, exist_ok=True)

    print("Generating boss sprites...")

    for boss_name, create_func in bosses.items():
        sprite = create_func()
        filename = f"boss_{boss_name}.png"
        filepath = os.path.join(sprites_dir, filename)
        pygame.image.save(sprite, filepath)
        print(f"  ✓ bosses/{filename}")

    print(f"\n✅ Boss sprites saved to {os.path.abspath(sprites_dir)}")
    pygame.quit()


if __name__ == "__main__":
    main()
