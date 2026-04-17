"""
Generate pixel art sprites for all 5 stages.
Each stage has unique enemy types with cohesive pixel art style.
"""
import os
import pygame


def _surface(width, height):
    return pygame.Surface((width, height), pygame.SRCALPHA)


def _draw_outline_rect(sheet, color, rect, outline=(20, 18, 24)):
    pygame.draw.rect(sheet, color, rect)
    pygame.draw.rect(sheet, outline, rect, 1)


# ===== STAGE 1: MAD FOREST - Vampire enemies =====
def create_stage1_vampire_basic(width=30, height=36, frames=4):
    """Vampire - Basic enemy for Stage 1."""
    sheet = _surface(width * frames, height)
    cloak = (35, 12, 40)
    cloak_hi = (60, 25, 70)
    skin = (216, 190, 184)
    hair = (18, 16, 18)
    red = (235, 50, 58)
    outline = (16, 12, 18)

    for frame in range(frames):
        ox = frame * width
        sway = -1 if frame in (0, 2) else 1
        bob = 0 if frame in (0, 2) else 1

        # High collar (High neck cape characteristic of VS)
        pygame.draw.polygon(sheet, cloak, [
            (ox + 7, 10 + bob), (ox + 23, 10 + bob), (ox + 15, 14 + bob)
        ])
        
        # Cape body with shading
        pygame.draw.polygon(sheet, cloak, [
            (ox + 5, 14 + bob), (ox + 25, 14 + bob),
            (ox + 25 + sway, 34), (ox + 15, 31), (ox + 5 - sway, 34)
        ])
        # Cape Highlight
        pygame.draw.line(sheet, cloak_hi, (ox + 8, 15 + bob), (ox + 6 + sway, 30), 1)

        pygame.draw.lines(sheet, outline, True, [
            (ox + 5, 14 + bob), (ox + 25, 14 + bob),
            (ox + 25 + sway, 34), (ox + 15, 31), (ox + 5 - sway, 34)
        ], 1)

        # Body
        _draw_outline_rect(sheet, (76, 28, 82), (ox + 9, 14 + bob, 12, 15), outline)

        # Head
        _draw_outline_rect(sheet, skin, (ox + 10, 3 + bob, 10, 11), outline)
        pygame.draw.rect(sheet, hair, (ox + 9, 2 + bob, 12, 5))

        # Red eyes
        pygame.draw.rect(sheet, red, (ox + 12, 8 + bob, 2, 2))
        pygame.draw.rect(sheet, red, (ox + 16, 8 + bob, 2, 2))

        # Legs
        _draw_outline_rect(sheet, (76, 28, 82), (ox + 10 + sway, 29, 4, 6), outline)
        _draw_outline_rect(sheet, (76, 28, 82), (ox + 16 - sway, 29, 4, 6), outline)

    return sheet


def create_stage1_vampire_bat(width=24, height=24, frames=4):
    """Vampire Bat - Fast enemy for Stage 1."""
    sheet = _surface(width * frames, height)
    body = (40, 25, 30)
    wing = (70, 35, 45)
    wing_hi = (100, 50, 60)
    eye = (255, 72, 72)
    outline = (18, 12, 12)

    for frame in range(frames):
        ox = frame * width
        flap = frame % 4

        # Ears (Pointy)
        pygame.draw.polygon(sheet, body, [(ox + 10, 9), (ox + 9, 5), (ox + 11, 10)])
        pygame.draw.polygon(sheet, body, [(ox + 14, 9), (ox + 15, 5), (ox + 13, 10)])

        # Body
        pygame.draw.ellipse(sheet, body, (ox + 9, 9, 6, 8))
        pygame.draw.ellipse(sheet, outline, (ox + 9, 9, 6, 8), 1)

        # Jagged Wings
        if flap in (0, 2):
            left = [(ox + 9, 11), (ox + 2, 2), (ox + 5, 8), (ox + 1, 6), (ox + 7, 13)]
            right = [(ox + 15, 11), (ox + 22, 2), (ox + 19, 8), (ox + 23, 6), (ox + 17, 13)]
        else:
            left = [(ox + 9, 13), (ox + 1, 18), (ox + 4, 15), (ox + 0, 21), (ox + 7, 15)]
            right = [(ox + 15, 13), (ox + 23, 18), (ox + 20, 15), (ox + 24, 21), (ox + 17, 15)]

        pygame.draw.polygon(sheet, wing, left)
        pygame.draw.polygon(sheet, wing, right)
        pygame.draw.lines(sheet, outline, True, left, 1)
        pygame.draw.lines(sheet, outline, True, right, 1)

        # Eyes
        pygame.draw.rect(sheet, eye, (ox + 10, 11, 1, 1))
        pygame.draw.rect(sheet, eye, (ox + 13, 11, 1, 1))

    return sheet


def create_stage1_vampire_lord(width=50, height=50, frames=4):
    """Vampire Lord - Tank enemy for Stage 1."""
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

        # Cape
        pygame.draw.polygon(sheet, cape, [
            (ox + 10, 16 + bob), (ox + 40, 16 + bob),
            (ox + 44 + sway, 46), (ox + 25, 43), (ox + 6 - sway, 46)
        ])
        pygame.draw.lines(sheet, outline, True, [
            (ox + 10, 16 + bob), (ox + 40, 16 + bob),
            (ox + 44 + sway, 46), (ox + 25, 43), (ox + 6 - sway, 46)
        ], 1)

        # Body armor
        _draw_outline_rect(sheet, armor, (ox + 14, 16 + bob, 22, 24), outline)
        pygame.draw.rect(sheet, armor_hi, (ox + 16, 19 + bob, 18, 4))
        pygame.draw.rect(sheet, gold, (ox + 24, 18 + bob, 2, 13))

        # Crown
        pygame.draw.rect(sheet, gold, (ox + 16, 0 + bob, 18, 4))
        pygame.draw.polygon(sheet, gold, [(ox + 18, 0 + bob), (ox + 20, -3 + bob), (ox + 22, 0 + bob)])
        pygame.draw.polygon(sheet, gold, [(ox + 24, 0 + bob), (ox + 26, -4 + bob), (ox + 28, 0 + bob)])
        pygame.draw.polygon(sheet, gold, [(ox + 30, 0 + bob), (ox + 32, -3 + bob), (ox + 34, 0 + bob)])

        # Head
        _draw_outline_rect(sheet, skin, (ox + 15, 4 + bob, 20, 12), outline)
        pygame.draw.rect(sheet, hair, (ox + 14, 3 + bob, 22, 5))

        # Eyes
        pygame.draw.rect(sheet, eye, (ox + 20, 9 + bob, 3, 2))
        pygame.draw.rect(sheet, eye, (ox + 27, 9 + bob, 3, 2))

        # Legs
        _draw_outline_rect(sheet, armor, (ox + 17 - sway, 40, 7, 8), outline)
        _draw_outline_rect(sheet, armor, (ox + 26 + sway, 40, 7, 8), outline)

    return sheet


def create_stage1_vampire_swarm(width=16, height=16, frames=4):
    """Vampire Thrall - Swarm enemy for Stage 1."""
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

    return sheet


# ===== STAGE 2: INLAID LIBRARY - Undead enemies =====
def create_stage2_skeleton(width=28, height=36, frames=4):
    """Skeleton Warrior - Stage 2 enemy."""
    sheet = _surface(width * frames, height)
    bone = (245, 245, 230)
    bone_dark = (160, 155, 145)
    eye = (255, 50, 50)
    outline = (40, 38, 35)

    for frame in range(frames):
        ox = frame * width
        bob = 0 if frame in (0, 2) else 1
        sway = -1 if frame in (0, 2) else 1

        # Skull with shading
        pygame.draw.ellipse(sheet, bone_dark, (ox + 9, 2 + bob + 1, 10, 10))
        pygame.draw.ellipse(sheet, bone, (ox + 9, 2 + bob, 10, 10))
        pygame.draw.ellipse(sheet, outline, (ox + 9, 2 + bob, 10, 10), 1)

        # Eye sockets
        pygame.draw.ellipse(sheet, (30, 30, 30), (ox + 11, 5 + bob, 2, 2))
        pygame.draw.ellipse(sheet, (30, 30, 30), (ox + 15, 5 + bob, 2, 2))
        pygame.draw.rect(sheet, eye, (ox + 11, 5 + bob, 2, 2))
        pygame.draw.rect(sheet, eye, (ox + 15, 5 + bob, 2, 2))

        # Jaw
        pygame.draw.rect(sheet, bone_dark, (ox + 11, 9 + bob, 6, 2))

        # Ribs
        for i in range(3):
            y = 13 + bob + i * 3
            pygame.draw.line(sheet, bone, (ox + 10, y), (ox + 18, y), 2)

        # Spine and ribs details
        pygame.draw.line(sheet, outline, (ox + 14, 12 + bob), (ox + 14, 27 + bob), 2)
        for i in range(3):
            y = 13 + bob + i * 4
            pygame.draw.line(sheet, bone, (ox + 10, y), (ox + 12, y), 2)
            pygame.draw.line(sheet, bone, (ox + 16, y), (ox + 18, y), 2)

        # Legs
        pygame.draw.line(sheet, bone, (ox + 12 + sway, 28), (ox + 10 + sway, 35), 2)
        pygame.draw.line(sheet, bone, (ox + 16 - sway, 28), (ox + 18 - sway, 35), 2)

    return sheet


def create_stage2_zombie(width=32, height=38, frames=4):
    """Zombie - Slow tough enemy for Stage 2."""
    sheet = _surface(width * frames, height)
    skin = (80, 120, 60)
    skin_dark = (60, 90, 45)
    cloth = (60, 50, 40)
    eye = (255, 200, 100)
    outline = (40, 60, 30)

    for frame in range(frames):
        ox = frame * width
        bob = 0 if frame in (0, 2) else 1
        sway = -2 if frame in (0, 2) else 2

        # Body
        _draw_outline_rect(sheet, cloth, (ox + 8, 14 + bob, 16, 18), outline)

        # Head
        pygame.draw.ellipse(sheet, skin, (ox + 9, 2 + bob, 14, 12))
        pygame.draw.ellipse(sheet, outline, (ox + 9, 2 + bob, 14, 12), 1)

        # Eyes
        pygame.draw.rect(sheet, eye, (ox + 11, 6 + bob, 3, 2))
        pygame.draw.rect(sheet, eye, (ox + 18, 6 + bob, 3, 2))

        # Mouth
        pygame.draw.line(sheet, (40, 30, 20), (ox + 12, 11 + bob), (ox + 20, 11 + bob), 2)

        # Arms
        pygame.draw.line(sheet, skin_dark, (ox + 8, 16 + bob), (ox + 3 + sway, 22 + bob), 3)
        pygame.draw.line(sheet, skin_dark, (ox + 24, 16 + bob), (ox + 29 - sway, 22 + bob), 3)

        # Legs
        _draw_outline_rect(sheet, cloth, (ox + 10 + sway, 32, 5, 5), outline)
        _draw_outline_rect(sheet, cloth, (ox + 17 - sway, 32, 5, 5), outline)

    return sheet


def create_stage2_ghost(width=26, height=34, frames=4):
    """Ghost - Phasing enemy for Stage 2."""
    sheet = _surface(width * frames, height)
    body = (200, 200, 255)
    body_trans = (180, 180, 235)
    eye = (50, 50, 100)

    for frame in range(frames):
        ox = frame * width
        bob = int(3 * (0.5 + 0.5 * ((frame % 4) / 3)))

        # Ghost body (rounded top, wavy bottom)
        points = [
            (ox + 3, 12 + bob),
            (ox + 3, 6 + bob),
            (ox + 13, 2 + bob),
            (ox + 23, 6 + bob),
            (ox + 23, 12 + bob),
            (ox + 23, 28 + bob),
            (ox + 18, 26 + bob),
            (ox + 13, 28 + bob),
            (ox + 8, 26 + bob),
            (ox + 3, 28 + bob),
        ]
        pygame.draw.polygon(sheet, body, points)
        pygame.draw.polygon(sheet, body_trans, points, 1)

        # Eyes
        pygame.draw.ellipse(sheet, eye, (ox + 7, 8 + bob, 4, 5))
        pygame.draw.ellipse(sheet, eye, (ox + 15, 8 + bob, 4, 5))
        pygame.draw.ellipse(sheet, (255, 255, 255), (ox + 8, 9 + bob, 2, 2))
        pygame.draw.ellipse(sheet, (255, 255, 255), (ox + 16, 9 + bob, 2, 2))

    return sheet


def create_stage2_mummy(width=30, height=36, frames=4):
    """Mummy - Slow projectile enemy for Stage 2."""
    sheet = _surface(width * frames, height)
    wrap = (200, 180, 120)
    wrap_dark = (160, 140, 90)
    eye = (255, 100, 50)
    outline = (100, 80, 50)

    for frame in range(frames):
        ox = frame * width
        bob = 0 if frame in (0, 2) else 1
        sway = -1 if frame in (0, 2) else 1

        # Body wrapped
        _draw_outline_rect(sheet, wrap, (ox + 7, 12 + bob, 16, 20), outline)

        # Wrapping lines
        for i in range(4):
            y = 14 + bob + i * 5
            pygame.draw.line(sheet, wrap_dark, (ox + 8, y), (ox + 22, y), 1)

        # Head wrapped
        pygame.draw.ellipse(sheet, wrap, (ox + 8, 2 + bob, 14, 10))
        pygame.draw.ellipse(sheet, outline, (ox + 8, 2 + bob, 14, 10), 1)

        # Eyes
        pygame.draw.rect(sheet, eye, (ox + 11, 5 + bob, 2, 2))
        pygame.draw.rect(sheet, eye, (ox + 17, 5 + bob, 2, 2))

        # Legs
        _draw_outline_rect(sheet, wrap, (ox + 9 + sway, 32, 5, 3), outline)
        _draw_outline_rect(sheet, wrap, (ox + 16 - sway, 32, 5, 3), outline)

    return sheet


# ===== CÁC STAGE KHÁC GIỮ NGUYÊN ... =====

def main():
    pygame.init()

    # Tự động xác định đường dẫn sprites/ từ thư mục gốc
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sprites_dir = os.path.join(base_dir, "sprites")

    stages = {
        "stage_1": {
            "vampire_basic": create_stage1_vampire_basic,
            "vampire_bat": create_stage1_vampire_bat,
            "vampire_lord": create_stage1_vampire_lord,
            "vampire_swarm": create_stage1_vampire_swarm,
        },
        "stage_2": {
            "skeleton": create_stage2_skeleton,
            "zombie": create_stage2_zombie,
            "ghost": create_stage2_ghost,
            "mummy": create_stage2_mummy,
        },
        # ... (Stage 3, 4, 5 tương tự)
    }

    print(f"Generating stage-specific pixel art sprites in: {sprites_dir}")

    for stage_name, enemies in stages.items():
        stage_dir = os.path.join(sprites_dir, stage_name)
        os.makedirs(stage_dir, exist_ok=True)

        for enemy_name, create_func in enemies.items():
            sprite = create_func()
            filename = f"enemy_{enemy_name}.png"
            filepath = os.path.join(stage_dir, filename)
            pygame.image.save(sprite, filepath)
            print(f"  ✓ {stage_name}/{filename}")

    print(f"\n✅ All sprites saved successfully.")
    pygame.quit()


if __name__ == "__main__":
    main()