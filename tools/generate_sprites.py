"""
Generate cohesive pixel art sprites for a Vampire Survivors-style project.
Theme: holy hunter vs vampire horde.
Exports sprite sheets directly to sprites/*.png for the current pygame codebase.
"""
import os
import pygame


def _surface(width, height):
    return pygame.Surface((width, height), pygame.SRCALPHA)


def _shadow(color, amount=35):
    return tuple(max(0, c - amount) for c in color[:3])


def _highlight(color, amount=35):
    return tuple(min(255, c + amount) for c in color[:3])


def _draw_outline_rect(sheet, color, rect, outline=(20, 18, 24)):
    pygame.draw.rect(sheet, color, rect)
    pygame.draw.rect(sheet, outline, rect, 1)


def create_sprite_sheet_hunter(width=32, height=48, frames=4):
    """Create a vampire-survivors-like holy hunter."""
    sheet = _surface(width * frames, height)

    armor = (72, 78, 92)
    armor_hi = (126, 136, 156)
    cloth = (132, 32, 38)
    leather = (96, 62, 38)
    skin = (228, 202, 176)
    hair = (42, 24, 18)
    gold = (224, 188, 76)
    holy = (135, 220, 255)
    outline = (18, 14, 20)

    for frame in range(frames):
        ox = frame * width
        bob = 0 if frame in (0, 2) else 1
        leg_shift = -1 if frame in (0, 2) else 1
        arm_shift = 1 if frame in (1, 3) else -1

        # Cape
        pygame.draw.polygon(sheet, cloth, [
            (ox + 8, 18 + bob),
            (ox + 24, 18 + bob),
            (ox + 25 + arm_shift, 41),
            (ox + 16, 38),
            (ox + 7 - arm_shift, 41),
        ])
        pygame.draw.lines(sheet, outline, True, [
            (ox + 8, 18 + bob),
            (ox + 24, 18 + bob),
            (ox + 25 + arm_shift, 41),
            (ox + 16, 38),
            (ox + 7 - arm_shift, 41),
        ], 1)

        # Legs
        _draw_outline_rect(sheet, armor, (ox + 10 + leg_shift, 33 + bob, 5, 10), outline)
        _draw_outline_rect(sheet, armor, (ox + 17 - leg_shift, 33 + bob, 5, 10), outline)
        _draw_outline_rect(sheet, leather, (ox + 9 + leg_shift, 42 + bob, 7, 4), outline)
        _draw_outline_rect(sheet, leather, (ox + 16 - leg_shift, 42 + bob, 7, 4), outline)

        # Body armor
        _draw_outline_rect(sheet, armor, (ox + 8, 15 + bob, 16, 18), outline)
        pygame.draw.rect(sheet, armor_hi, (ox + 10, 17 + bob, 12, 4))
        pygame.draw.rect(sheet, gold, (ox + 14, 18 + bob, 2, 10))
        pygame.draw.rect(sheet, gold, (ox + 12, 22 + bob, 6, 2))
        pygame.draw.rect(sheet, gold, (ox + 12, 26 + bob, 8, 2))

        # Belt
        pygame.draw.rect(sheet, leather, (ox + 9, 28 + bob, 14, 3))
        pygame.draw.rect(sheet, gold, (ox + 14, 28 + bob, 4, 3))

        # Head
        _draw_outline_rect(sheet, skin, (ox + 10, 4 + bob, 12, 11), outline)
        pygame.draw.rect(sheet, hair, (ox + 10, 4 + bob, 12, 4))
        pygame.draw.rect(sheet, hair, (ox + 8, 6 + bob, 3, 6))
        pygame.draw.rect(sheet, hair, (ox + 21, 6 + bob, 3, 6))

        # Eyes
        if frame == 3:
            pygame.draw.line(sheet, holy, (ox + 12, 10 + bob), (ox + 14, 10 + bob), 1)
            pygame.draw.line(sheet, holy, (ox + 18, 10 + bob), (ox + 20, 10 + bob), 1)
        else:
            pygame.draw.rect(sheet, holy, (ox + 12, 9 + bob, 2, 2))
            pygame.draw.rect(sheet, holy, (ox + 18, 9 + bob, 2, 2))

        # Arms
        _draw_outline_rect(sheet, armor, (ox + 4 + arm_shift, 18 + bob, 5, 11), outline)
        _draw_outline_rect(sheet, armor, (ox + 23 - arm_shift, 18 + bob, 5, 11), outline)
        pygame.draw.rect(sheet, armor_hi, (ox + 4 + arm_shift, 18 + bob, 5, 3))
        pygame.draw.rect(sheet, armor_hi, (ox + 23 - arm_shift, 18 + bob, 5, 3))

        # Weapon hand
        pygame.draw.rect(sheet, skin, (ox + 3 + arm_shift, 28 + bob, 5, 3))
        pygame.draw.rect(sheet, skin, (ox + 24 - arm_shift, 28 + bob, 5, 3))

        # Whip / blade silhouette alternating side
        if frame in (0, 1):
            pygame.draw.rect(sheet, gold, (ox + 27, 14 + bob, 2, 16))
            pygame.draw.rect(sheet, (224, 224, 234), (ox + 28, 10 + bob, 2, 12))
        else:
            pygame.draw.rect(sheet, gold, (ox + 2, 14 + bob, 2, 16))
            pygame.draw.rect(sheet, (224, 224, 234), (ox + 1, 10 + bob, 2, 12))

    return sheet


def create_sprite_sheet_vampire_basic(width=30, height=36, frames=4):
    """Basic vampire stalker."""
    sheet = _surface(width * frames, height)

    cloak = (46, 18, 52)
    cloth = (76, 28, 82)
    skin = (216, 190, 184)
    hair = (18, 16, 18)
    red = (235, 50, 58)
    white = (245, 245, 245)
    outline = (16, 12, 18)

    for frame in range(frames):
        ox = frame * width
        sway = -1 if frame in (0, 2) else 1
        bob = 0 if frame in (0, 2) else 1

        pygame.draw.polygon(sheet, cloak, [
            (ox + 7, 14 + bob),
            (ox + 23, 14 + bob),
            (ox + 25 + sway, 34),
            (ox + 15, 31),
            (ox + 5 - sway, 34)
        ])
        pygame.draw.lines(sheet, outline, True, [
            (ox + 7, 14 + bob),
            (ox + 23, 14 + bob),
            (ox + 25 + sway, 34),
            (ox + 15, 31),
            (ox + 5 - sway, 34)
        ], 1)

        _draw_outline_rect(sheet, cloth, (ox + 9, 14 + bob, 12, 15), outline)
        pygame.draw.rect(sheet, _highlight(cloth, 20), (ox + 10, 16 + bob, 10, 3))

        _draw_outline_rect(sheet, skin, (ox + 10, 3 + bob, 10, 11), outline)
        pygame.draw.rect(sheet, hair, (ox + 9, 2 + bob, 12, 5))
        pygame.draw.rect(sheet, hair, (ox + 8, 4 + bob, 3, 8))
        pygame.draw.rect(sheet, hair, (ox + 19, 4 + bob, 3, 8))

        if frame == 3:
            pygame.draw.line(sheet, red, (ox + 12, 9 + bob), (ox + 14, 9 + bob), 1)
            pygame.draw.line(sheet, red, (ox + 16, 9 + bob), (ox + 18, 9 + bob), 1)
        else:
            pygame.draw.rect(sheet, red, (ox + 12, 8 + bob, 2, 2))
            pygame.draw.rect(sheet, red, (ox + 16, 8 + bob, 2, 2))

        pygame.draw.rect(sheet, white, (ox + 13, 12 + bob, 1, 2))
        pygame.draw.rect(sheet, white, (ox + 16, 12 + bob, 1, 2))

        _draw_outline_rect(sheet, cloth, (ox + 10 + sway, 29, 4, 6), outline)
        _draw_outline_rect(sheet, cloth, (ox + 16 - sway, 29, 4, 6), outline)

    return sheet


def create_sprite_sheet_vampire_bat(width=24, height=24, frames=4):
    """Fast bat enemy."""
    sheet = _surface(width * frames, height)

    body = (64, 40, 42)
    wing = (84, 46, 52)
    eye = (255, 72, 72)
    outline = (18, 12, 12)

    for frame in range(frames):
        ox = frame * width
        flap = frame % 4

        pygame.draw.ellipse(sheet, body, (ox + 9, 9, 6, 8))
        pygame.draw.ellipse(sheet, outline, (ox + 9, 9, 6, 8), 1)

        if flap in (0, 2):
            left = [(ox + 9, 11), (ox + 1, 4), (ox + 7, 12)]
            right = [(ox + 15, 11), (ox + 23, 4), (ox + 17, 12)]
        else:
            left = [(ox + 9, 14), (ox + 1, 20), (ox + 7, 15)]
            right = [(ox + 15, 14), (ox + 23, 20), (ox + 17, 15)]

        pygame.draw.polygon(sheet, wing, left)
        pygame.draw.polygon(sheet, wing, right)
        pygame.draw.lines(sheet, outline, True, left, 1)
        pygame.draw.lines(sheet, outline, True, right, 1)

        pygame.draw.rect(sheet, eye, (ox + 10, 11, 1, 1))
        pygame.draw.rect(sheet, eye, (ox + 13, 11, 1, 1))

    return sheet


def create_sprite_sheet_vampire_lord(width=50, height=50, frames=4):
    """Large elite vampire lord."""
    sheet = _surface(width * frames, height)

    cape = (100, 8, 16)
    armor = (42, 22, 48)
    armor_hi = (88, 48, 98)
    skin = (214, 188, 182)
    hair = (18, 12, 16)
    gold = (216, 176, 62)
    eye = (255, 58, 58)
    outline = (16, 12, 18)

    for frame in range(frames):
        ox = frame * width
        sway = -2 if frame in (0, 2) else 2
        bob = 0 if frame in (0, 2) else 1

        pygame.draw.polygon(sheet, cape, [
            (ox + 10, 16 + bob),
            (ox + 40, 16 + bob),
            (ox + 44 + sway, 46),
            (ox + 25, 43),
            (ox + 6 - sway, 46),
        ])
        pygame.draw.lines(sheet, outline, True, [
            (ox + 10, 16 + bob),
            (ox + 40, 16 + bob),
            (ox + 44 + sway, 46),
            (ox + 25, 43),
            (ox + 6 - sway, 46),
        ], 1)

        _draw_outline_rect(sheet, armor, (ox + 14, 16 + bob, 22, 24), outline)
        pygame.draw.rect(sheet, armor_hi, (ox + 16, 19 + bob, 18, 4))
        pygame.draw.rect(sheet, gold, (ox + 24, 18 + bob, 2, 13))
        pygame.draw.rect(sheet, gold, (ox + 19, 24 + bob, 12, 2))

        _draw_outline_rect(sheet, skin, (ox + 15, 4 + bob, 20, 12), outline)
        pygame.draw.rect(sheet, hair, (ox + 14, 3 + bob, 22, 5))
        pygame.draw.rect(sheet, hair, (ox + 13, 4 + bob, 4, 13))
        pygame.draw.rect(sheet, hair, (ox + 33, 4 + bob, 4, 13))

        # Crown
        pygame.draw.rect(sheet, gold, (ox + 16, 0 + bob, 18, 4))
        pygame.draw.polygon(sheet, gold, [(ox + 18, 0 + bob), (ox + 20, -3 + bob), (ox + 22, 0 + bob)])
        pygame.draw.polygon(sheet, gold, [(ox + 24, 0 + bob), (ox + 26, -4 + bob), (ox + 28, 0 + bob)])
        pygame.draw.polygon(sheet, gold, [(ox + 30, 0 + bob), (ox + 32, -3 + bob), (ox + 34, 0 + bob)])

        if frame == 3:
            pygame.draw.line(sheet, eye, (ox + 20, 10 + bob), (ox + 23, 10 + bob), 2)
            pygame.draw.line(sheet, eye, (ox + 27, 10 + bob), (ox + 30, 10 + bob), 2)
        else:
            pygame.draw.rect(sheet, eye, (ox + 20, 9 + bob, 3, 2))
            pygame.draw.rect(sheet, eye, (ox + 27, 9 + bob, 3, 2))

        pygame.draw.rect(sheet, (245, 245, 245), (ox + 21, 14 + bob, 2, 3))
        pygame.draw.rect(sheet, (245, 245, 245), (ox + 27, 14 + bob, 2, 3))

        _draw_outline_rect(sheet, armor, (ox + 6 + sway, 18 + bob, 8, 17), outline)
        _draw_outline_rect(sheet, armor, (ox + 36 - sway, 18 + bob, 8, 17), outline)
        pygame.draw.rect(sheet, skin, (ox + 6 + sway, 35 + bob, 8, 4))
        pygame.draw.rect(sheet, skin, (ox + 36 - sway, 35 + bob, 8, 4))

        _draw_outline_rect(sheet, armor, (ox + 17 - sway, 40, 7, 8), outline)
        _draw_outline_rect(sheet, armor, (ox + 26 + sway, 40, 7, 8), outline)
        pygame.draw.rect(sheet, (58, 40, 36), (ox + 16 - sway, 47, 9, 3))
        pygame.draw.rect(sheet, (58, 40, 36), (ox + 26 + sway, 47, 9, 3))

    return sheet


def create_sprite_sheet_vampire_swarm(width=16, height=16, frames=4):
    """Small thrall / ghoul swarm."""
    sheet = _surface(width * frames, height)

    cloak = (34, 26, 42)
    skin = (202, 186, 170)
    eye = (255, 66, 66)
    outline = (16, 12, 18)

    for frame in range(frames):
        ox = frame * width
        wobble = -1 if frame in (0, 2) else 1

        pygame.draw.ellipse(sheet, cloak, (ox + 2 + wobble, 6, 11, 9))
        pygame.draw.ellipse(sheet, outline, (ox + 2 + wobble, 6, 11, 9), 1)
        pygame.draw.circle(sheet, skin, (ox + 8, 6), 4)
        pygame.draw.circle(sheet, outline, (ox + 8, 6), 4, 1)
        pygame.draw.rect(sheet, eye, (ox + 6, 5, 1, 1))
        pygame.draw.rect(sheet, eye, (ox + 9, 5, 1, 1))
        pygame.draw.rect(sheet, (245, 245, 245), (ox + 7, 8, 1, 1))
        pygame.draw.rect(sheet, (245, 245, 245), (ox + 9, 8, 1, 1))

    return sheet


def create_sprite_xp_orb(size=14):
    """Holy XP orb with glow."""
    orb = _surface(size, size)
    c = size // 2

    pygame.draw.circle(orb, (255, 228, 120, 70), (c, c), c)
    pygame.draw.circle(orb, (255, 208, 54), (c, c), c - 2)
    pygame.draw.circle(orb, (255, 248, 210), (c - 2, c - 2), 3)
    pygame.draw.rect(orb, (255, 250, 220), (c - 1, c - 4, 2, 8))
    pygame.draw.rect(orb, (255, 250, 220), (c - 4, c - 1, 8, 2))
    return orb


def main():
    pygame.init()

    sprites_dir = "sprites"
    os.makedirs(sprites_dir, exist_ok=True)

    print("Generating cohesive Vampire Survivors-style sprites...")

    pygame.image.save(create_sprite_sheet_hunter(), os.path.join(sprites_dir, "player.png"))
    pygame.image.save(create_sprite_sheet_vampire_basic(), os.path.join(sprites_dir, "enemy_basic.png"))
    pygame.image.save(create_sprite_sheet_vampire_bat(), os.path.join(sprites_dir, "enemy_fast.png"))
    pygame.image.save(create_sprite_sheet_vampire_lord(), os.path.join(sprites_dir, "enemy_tank.png"))
    pygame.image.save(create_sprite_sheet_vampire_swarm(), os.path.join(sprites_dir, "enemy_swarm.png"))
    pygame.image.save(create_sprite_xp_orb(), os.path.join(sprites_dir, "xp_orb.png"))

    print("Saved sprites to:", os.path.abspath(sprites_dir))
    pygame.quit()


if __name__ == "__main__":
    main()
