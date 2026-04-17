import math
import pygame


class Projectile:
    """
    Projectile class for weapons.
    """

    def __init__(
        self,
        x,
        y,
        direction,
        speed,
        damage,
        radius=5,
        color=(255, 255, 0),
        duration=3.0,
        projectile_type="normal",
        angle=0,
    ):
        self.x = x
        self.y = y
        self.direction = direction
        self.speed = speed
        self.damage = damage
        self.radius = radius
        self.color = color
        self.duration = duration
        self.age = 0

        self.projectile_type = projectile_type
        self.angle = angle

        self.piercing = False
        self.pierce_count = 0
        self.max_pierces = 0

        self.fire_dot = 0
        self.fire_duration = 3.0

        self.ice_slow = 0
        self.ice_slow_duration = 0

        self.chain_count = 0
        self.chain_range = 0

        self.can_split = False

    def update(self, dt):
        self.x += self.direction[0] * self.speed * dt
        self.y += self.direction[1] * self.speed * dt
        self.age += dt
        return self.age >= self.duration

    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)

        if self.projectile_type == "fire":
            for i in range(3):
                trail_x = int(self.x - self.direction[0] * (i + 1) * 5)
                trail_y = int(self.y - self.direction[1] * (i + 1) * 5)
                trail_radius = max(1, self.radius - i)
                pygame.draw.circle(screen, (255, 200 - i * 45, 50), (trail_x, trail_y), trail_radius)

        elif self.projectile_type == "ice":
            ice_size = self.radius + 2
            points = [
                (int(self.x), int(self.y) - ice_size),
                (int(self.x) + ice_size, int(self.y)),
                (int(self.x), int(self.y) + ice_size),
                (int(self.x) - ice_size, int(self.y)),
            ]
            pygame.draw.polygon(screen, (150, 220, 255), points)

        elif self.projectile_type == "lightning":
            for i in range(2):
                spark_radius = self.radius + 5 + i * 3
                spark_surf = pygame.Surface((spark_radius * 2, spark_radius * 2), pygame.SRCALPHA)
                pygame.draw.circle(
                    spark_surf,
                    (255, 255, 100, 150 - i * 50),
                    (spark_radius, spark_radius),
                    spark_radius,
                    2,
                )
                screen.blit(spark_surf, (int(self.x) - spark_radius, int(self.y) - spark_radius))

        for i in range(2):
            glow_radius = self.radius + (i + 1) * 3
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), glow_radius, 1)


class Weapon:
    """
    Base weapon class.
    """

    def __init__(
        self,
        name,
        damage,
        fire_rate,
        projectile_speed,
        projectile_radius=5,
        projectile_color=(255, 255, 0),
        projectile_duration=3.0,
        projectile_type="normal",
        max_level=8,
    ):
        self.name = name
        self.original_name = name  # Keep original name for evolution tracking
        self.damage = damage
        self.fire_rate = fire_rate
        self.projectile_speed = projectile_speed
        self.projectile_radius = projectile_radius
        self.projectile_color = projectile_color
        self.projectile_duration = projectile_duration
        self.projectile_type = projectile_type
        self.cooldown = 0
        self.level = 1
        self.max_level = max_level
        self.evolved = False  # Track if weapon has been evolved
        self.piercing = False  # For evolved weapons
        self.max_pierces = 0  # For piercing weapons

    def update(self, dt):
        if self.cooldown > 0:
            self.cooldown -= dt

    def can_fire(self):
        return self.cooldown <= 0

    def fire(self, x, y, target_position=None, **kwargs):
        self.cooldown = 1.0 / max(0.1, self.fire_rate)

        if target_position:
            dx = target_position[0] - x
            dy = target_position[1] - y
            distance = math.sqrt(dx**2 + dy**2)
            if distance > 0:
                dx /= distance
                dy /= distance
            else:
                dx, dy = 1, 0
        else:
            dx, dy = 1, 0

        dual_shot = kwargs.pop("dual_shot", False)
        triple_shot = kwargs.pop("triple_shot", False)
        extra_projectiles = kwargs.pop("extra_projectiles", 0)

        spread_angles = [0]
        if triple_shot:
            spread_angles = [-15, 0, 15]
        elif dual_shot:
            spread_angles = [-10, 10]

        if extra_projectiles > 0:
            spread_angles = self._expand_spread(spread_angles, extra_projectiles)

        projectiles = []
        base_angle = math.degrees(math.atan2(dy, dx))
        for angle_offset in spread_angles:
            rad = math.radians(base_angle + angle_offset)
            direction = (math.cos(rad), math.sin(rad))
            proj = self.create_projectile(x, y, direction, angle=angle_offset, **kwargs)
            projectiles.append(proj)

        return projectiles

    def _expand_spread(self, base_angles, extra_projectiles):
        angles = list(base_angles)
        step = 12
        side = -1
        magnitude = 1

        while len(angles) < len(base_angles) + extra_projectiles:
            angles.append(side * step * magnitude)
            side *= -1
            if side == -1:
                magnitude += 1

        return sorted(set(angles))

    def create_projectile(self, x, y, direction, **kwargs):
        projectile_type = kwargs.pop("projectile_type", self.projectile_type)
        angle = kwargs.pop("angle", 0)
        piercing = kwargs.pop("piercing", False)
        max_pierces = kwargs.pop("max_pierces", 0)
        fire_dot = kwargs.pop("fire_dot", 0)
        fire_duration = kwargs.pop("fire_duration", 3.0)
        ice_slow = kwargs.pop("ice_slow", 0)
        ice_slow_duration = kwargs.pop("ice_slow_duration", 2.0)
        chain_count = kwargs.pop("chain_count", 0)
        chain_range = kwargs.pop("chain_range", 100)
        can_split = kwargs.pop("can_split", False)
        color = kwargs.pop("color", self.projectile_color)
        radius = kwargs.pop("radius", self.projectile_radius)
        duration = kwargs.pop("duration", self.projectile_duration)

        proj = Projectile(
            x,
            y,
            direction,
            self.projectile_speed,
            self.damage,
            radius=radius,
            color=color,
            duration=duration,
            projectile_type=projectile_type,
            angle=angle,
        )

        proj.piercing = piercing
        proj.max_pierces = max_pierces
        proj.fire_dot = fire_dot
        proj.fire_duration = fire_duration
        proj.ice_slow = ice_slow
        proj.ice_slow_duration = ice_slow_duration
        proj.chain_count = chain_count
        proj.chain_range = chain_range
        proj.can_split = can_split
        return proj

    def level_up(self):
        if self.level >= self.max_level:
            return False

        self.level += 1
        self.damage += 4
        self.fire_rate += 0.15
        return True


class MagicWand(Weapon):
    def __init__(self):
        super().__init__(
            "Magic Wand",
            damage=18,
            fire_rate=1.4,
            projectile_speed=420,
            projectile_radius=5,
            projectile_color=(255, 240, 120),
            projectile_duration=2.8,
            projectile_type="normal",
        )

    def level_up(self):
        if not super().level_up():
            return False
        self.damage += 2
        self.projectile_speed += 15
        return True


class Knife(Weapon):
    def __init__(self):
        super().__init__(
            "Knife",
            damage=14,
            fire_rate=2.4,
            projectile_speed=650,
            projectile_radius=4,
            projectile_color=(210, 210, 230),
            projectile_duration=1.3,
            projectile_type="normal",
        )

    def level_up(self):
        if not super().level_up():
            return False
        self.damage += 1
        self.fire_rate += 0.2
        return True


class Fireball(Weapon):
    def __init__(self):
        super().__init__(
            "Fireball",
            damage=28,
            fire_rate=0.8,
            projectile_speed=300,
            projectile_radius=10,
            projectile_color=(255, 110, 40),
            projectile_duration=2.5,
            projectile_type="fire",
        )

    def level_up(self):
        if not super().level_up():
            return False
        self.projectile_radius += 1
        return True


class IceShard(Weapon):
    def __init__(self):
        super().__init__(
            "Ice Shard",
            damage=12,
            fire_rate=2.2,
            projectile_speed=520,
            projectile_radius=4,
            projectile_color=(120, 210, 255),
            projectile_duration=2.5,
            projectile_type="ice",
        )

    def level_up(self):
        if not super().level_up():
            return False
        self.projectile_speed += 20
        return True


class LightningOrb(Weapon):
    def __init__(self):
        super().__init__(
            "Lightning Orb",
            damage=22,
            fire_rate=1.0,
            projectile_speed=360,
            projectile_radius=8,
            projectile_color=(255, 255, 100),
            projectile_duration=2.0,
            projectile_type="lightning",
        )

    def level_up(self):
        if not super().level_up():
            return False
        self.damage += 2
        return True


class Axe(Weapon):
    def __init__(self):
        super().__init__(
            "Axe",
            damage=34,
            fire_rate=0.65,
            projectile_speed=260,
            projectile_radius=9,
            projectile_color=(180, 180, 200),
            projectile_duration=2.6,
            projectile_type="normal",
        )

    def level_up(self):
        if not super().level_up():
            return False
        self.damage += 3
        self.projectile_radius += 1
        return True


class Cross(Weapon):
    """Cross - Boomerang weapon that returns."""

    def __init__(self):
        super().__init__(
            "Cross",
            damage=16,
            fire_rate=1.2,
            projectile_speed=300,
            projectile_radius=6,
            projectile_color=(255, 215, 0),
            projectile_duration=2.0,
            projectile_type="cross",
        )

    def level_up(self):
        if not super().level_up():
            return False
        self.damage += 2
        self.projectile_speed += 15
        return True


class KingBible(Weapon):
    """King Bible - Orbits around player as shield."""

    def __init__(self):
        super().__init__(
            "King Bible",
            damage=12,
            fire_rate=2.0,
            projectile_speed=200,
            projectile_radius=8,
            projectile_color=(180, 150, 255),
            projectile_duration=3.0,
            projectile_type="orbit",
        )

    def level_up(self):
        if not super().level_up():
            return False
        self.damage += 1
        self.projectile_radius += 1
        return True


class SantaWater(Weapon):
    """Santa Water - Creates damage zone on ground."""

    def __init__(self):
        super().__init__(
            "Santa Water",
            damage=20,
            fire_rate=0.8,
            projectile_speed=250,
            projectile_radius=12,
            projectile_color=(100, 200, 255),
            projectile_duration=4.0,
            projectile_type="zone",
        )

    def level_up(self):
        if not super().level_up():
            return False
        self.projectile_radius += 2
        self.fire_rate += 0.1
        return True


class LightningRing(Weapon):
    """Lightning Ring - Strikes enemies from above."""

    def __init__(self):
        super().__init__(
            "Lightning Ring",
            damage=25,
            fire_rate=0.9,
            projectile_speed=500,
            projectile_radius=10,
            projectile_color=(255, 255, 150),
            projectile_duration=1.5,
            projectile_type="lightning_strike",
        )

    def level_up(self):
        if not super().level_up():
            return False
        self.damage += 3
        return True


class Runetracer(Weapon):
    """Runetracer - Bouncing bullet."""

    def __init__(self):
        super().__init__(
            "Runetracer",
            damage=18,
            fire_rate=1.5,
            projectile_speed=350,
            projectile_radius=5,
            projectile_color=(200, 100, 255),
            projectile_duration=3.0,
            projectile_type="bounce",
        )

    def level_up(self):
        if not super().level_up():
            return False
        self.damage += 2
        self.projectile_speed += 10
        return True


class Garlic(Weapon):
    """Garlic - Aura damage around player."""

    def __init__(self):
        super().__init__(
            "Garlic",
            damage=8,
            fire_rate=1.0,
            projectile_speed=0,
            projectile_radius=80,
            projectile_color=(200, 255, 150),
            projectile_duration=0,
            projectile_type="aura",
        )
        self.aura_radius = 80

    def level_up(self):
        if not super().level_up():
            return False
        self.damage += 1
        self.aura_radius += 10
        return True


class WeaponManager:
    """
    Manages player weapons and auto-firing.
    """

    def __init__(self, player):
        self.player = player
        self.weapons = []
        self.projectiles = []
        self.weapon_factories = {
            "Magic Wand": MagicWand,
            "Knife": Knife,
            "Fireball": Fireball,
            "Ice Shard": IceShard,
            "Lightning Orb": LightningOrb,
            "Axe": Axe,
            "Cross": Cross,
            "King Bible": KingBible,
            "Santa Water": SantaWater,
            "Lightning Ring": LightningRing,
            "Runetracer": Runetracer,
            "Garlic": Garlic,
        }

        self.add_weapon(MagicWand())

    def add_weapon(self, weapon):
        if len(self.weapons) >= 6:
            return False
        if self.has_weapon(weapon.name):
            return False
        self.weapons.append(weapon)
        return True

    def has_weapon(self, weapon_name):
        return any(weapon.name == weapon_name for weapon in self.weapons)

    def get_weapon(self, weapon_name):
        for weapon in self.weapons:
            if weapon.name == weapon_name:
                return weapon
        return None

    def unlock_weapon(self, weapon_name):
        factory = self.weapon_factories.get(weapon_name)
        if not factory or self.has_weapon(weapon_name):
            return False
        return self.add_weapon(factory())

    def level_up_weapon(self, weapon_name):
        weapon = self.get_weapon(weapon_name)
        if not weapon:
            return False
        return weapon.level_up()

    def get_available_weapon_names(self):
        return [name for name in self.weapon_factories if not self.has_weapon(name)]

    def get_upgradable_weapons(self):
        return [weapon for weapon in self.weapons if weapon.level < weapon.max_level]

    def update(self, dt, enemies):
        new_projectiles = []

        for weapon in self.weapons:
            weapon.update(dt)

            if weapon.can_fire() and enemies:
                target = self.find_nearest_enemy(enemies)
                if target:
                    kwargs = self._get_projectile_kwargs(weapon)
                    projectiles = weapon.fire(
                        self.player.x,
                        self.player.y,
                        (target.x, target.y),
                        **kwargs,
                    )
                    new_projectiles.extend(projectiles)

        self.projectiles.extend(new_projectiles)
        return new_projectiles

    def _get_projectile_kwargs(self, weapon):
        kwargs = {
            "dual_shot": self.player.dual_shot,
            "triple_shot": self.player.triple_shot,
            "extra_projectiles": self.player.projectile_count_bonus,
        }

        if weapon.projectile_type == "fire" or self.player.fire_bullets:
            kwargs["projectile_type"] = "fire"
            kwargs["color"] = (255, 100, 20)
            kwargs["fire_dot"] = max(self.player.fire_damage, weapon.damage * 0.35)
            kwargs["fire_duration"] = 3.0
        elif weapon.projectile_type == "ice" or self.player.ice_bullets:
            kwargs["projectile_type"] = "ice"
            kwargs["color"] = (100, 200, 255)
            kwargs["ice_slow"] = self.player.slow_amount
            kwargs["ice_slow_duration"] = self.player.slow_duration
        elif weapon.projectile_type == "lightning" or self.player.lightning_bullets:
            kwargs["projectile_type"] = "lightning"
            kwargs["color"] = (255, 255, 50)
            kwargs["chain_count"] = self.player.chain_count
            kwargs["chain_range"] = self.player.chain_range
        else:
            kwargs["projectile_type"] = weapon.projectile_type
            kwargs["color"] = weapon.projectile_color

        if self.player.piercing:
            kwargs["piercing"] = True
            kwargs["max_pierces"] = 3 + self.player.projectile_count_bonus

        kwargs["can_split"] = self.player.split_shot
        kwargs["radius"] = weapon.projectile_radius
        kwargs["duration"] = weapon.projectile_duration
        return kwargs

    def update_projectiles(self, dt):
        expired = []
        active = []

        for proj in self.projectiles:
            if proj.update(dt):
                expired.append(proj)
            else:
                active.append(proj)

        self.projectiles = active
        return expired

    def find_nearest_enemy(self, enemies):
        if not enemies:
            return None

        min_distance = float("inf")
        nearest = None

        for enemy in enemies:
            dx = enemy.x - self.player.x
            dy = enemy.y - self.player.y
            distance = math.sqrt(dx**2 + dy**2)

            if distance < min_distance:
                min_distance = distance
                nearest = enemy

        return nearest

    def draw_projectiles(self, screen):
        for proj in self.projectiles:
            proj.draw(screen)
