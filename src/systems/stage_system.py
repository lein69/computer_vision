"""
Stage System - Multiple maps with different enemies and themes.
"""

import random


class Stage:
    """A stage/map in the game."""

    def __init__(self, name, description, enemy_pool, background_color, grid_color, enemy_types_available, boss_types):
        self.name = name
        self.description = description
        self.enemy_pool = enemy_pool  # List of enemy classes for this stage
        self.background_color = background_color
        self.grid_color = grid_color
        self.enemy_types_available = enemy_types_available  # Difficulty thresholds
        self.boss_types = boss_types
        self.unlocked = True


# Define all stages
STAGES = {
    "Mad Forest": Stage(
        name="Mad Forest",
        description="The dark forest where vampires roam",
        background_color=(30, 40, 30),  # Dark green
        grid_color=(40, 50, 40),
        enemy_pool=["BasicEnemy", "FastEnemy", "TankEnemy", "SwarmingEnemy"],
        enemy_types_available={
            1: ["BasicEnemy"],
            3: ["BasicEnemy", "FastEnemy", "SwarmingEnemy"],
            6: ["BasicEnemy", "FastEnemy", "TankEnemy", "SwarmingEnemy"],
        },
        boss_types=["Skeleton King"],
    ),
    "Inlaid Library": Stage(
        name="Inlaid Library",
        description="Ancient library haunted by undead",
        background_color=(40, 35, 45),  # Dark purple
        grid_color=(50, 45, 55),
        enemy_pool=["SkeletonEnemy", "GhostEnemy", "ZombieEnemy", "MummyEnemy"],
        enemy_types_available={
            1: ["SkeletonEnemy", "ZombieEnemy"],
            4: ["SkeletonEnemy", "GhostEnemy", "ZombieEnemy"],
            7: ["SkeletonEnemy", "GhostEnemy", "ZombieEnemy", "MummyEnemy"],
        },
        boss_types=["Vampire Lord"],
    ),
    "Dairy Plant": Stage(
        name="Dairy Plant",
        description="Corrupted factory filled with monsters",
        background_color=(45, 40, 35),  # Dark brown
        grid_color=(55, 50, 45),
        enemy_pool=["WerewolfEnemy", "DemonEnemy", "ShadowEnemy", "HarpyEnemy"],
        enemy_types_available={
            1: ["WerewolfEnemy", "ShadowEnemy"],
            4: ["WerewolfEnemy", "DemonEnemy", "ShadowEnemy"],
            7: ["WerewolfEnemy", "DemonEnemy", "ShadowEnemy", "HarpyEnemy"],
        },
        boss_types=["Demon"],
    ),
    "Gallo Tower": Stage(
        name="Gallo Tower",
        description="Tall tower with powerful enemies",
        background_color=(35, 35, 50),  # Dark blue
        grid_color=(45, 45, 60),
        enemy_pool=["WitchEnemy", "BansheeEnemy", "LizardmanEnemy", "CultistEnemy"],
        enemy_types_available={
            1: ["WitchEnemy", "LizardmanEnemy"],
            4: ["WitchEnemy", "BansheeEnemy", "LizardmanEnemy"],
            7: ["WitchEnemy", "BansheeEnemy", "LizardmanEnemy", "CultistEnemy"],
        },
        boss_types=["Golem"],
    ),
    "Bone Zone": Stage(
        name="Bone Zone",
        description="Land of the dead - all enemies appear",
        background_color=(25, 25, 25),  # Very dark
        grid_color=(35, 35, 35),
        enemy_pool=[
            "BasicEnemy", "FastEnemy", "TankEnemy", "SwarmingEnemy",
            "SkeletonEnemy", "ZombieEnemy", "GhostEnemy", "WerewolfEnemy",
            "WitchEnemy", "GolemEnemy", "BansheeEnemy", "DemonEnemy",
            "ShadowEnemy", "MummyEnemy", "HarpyEnemy", "LizardmanEnemy",
            "CultistEnemy", "RevenantEnemy"
        ],
        enemy_types_available={
            1: ["BasicEnemy", "SkeletonEnemy", "ShadowEnemy"],
            3: ["BasicEnemy", "FastEnemy", "SwarmingEnemy", "ZombieEnemy", "GhostEnemy"],
            6: ["TankEnemy", "WerewolfEnemy", "WitchEnemy", "DemonEnemy", "HarpyEnemy"],
            10: ["GolemEnemy", "BansheeEnemy", "MummyEnemy", "LizardmanEnemy"],
            15: ["CultistEnemy", "RevenantEnemy"],
        },
        boss_types=["Skeleton King", "Vampire Lord", "Demon", "Golem", "Reaper"],
    ),
}


class StageManager:
    """Manages stage selection and progression."""

    def __init__(self):
        self.stages = STAGES
        self.current_stage = None
        self.selected_stage = "Mad Forest"  # Default stage
        # All stages unlocked from start
        self.unlocked_stages = list(STAGES.keys())  # All 5 stages unlocked

    def select_stage(self, stage_name):
        """Select a stage for the next game."""
        if stage_name in self.stages and stage_name in self.unlocked_stages:
            self.selected_stage = stage_name
            self.current_stage = self.stages[stage_name]
            return True
        return False

    def unlock_stage(self, stage_name):
        """Unlock a new stage."""
        if stage_name in self.stages and stage_name not in self.unlocked_stages:
            self.unlocked_stages.append(stage_name)
            return True
        return False

    def get_stage_list(self):
        """Get list of all stages with unlock status."""
        result = []
        for name, stage in self.stages.items():
            stage_copy = Stage(
                name=stage.name,
                description=stage.description,
                enemy_pool=stage.enemy_pool,
                background_color=stage.background_color,
                grid_color=stage.grid_color,
                enemy_types_available=stage.enemy_types_available,
                boss_types=stage.boss_types,
            )
            stage_copy.unlocked = name in self.unlocked_stages
            result.append(stage_copy)
        return result

    def get_enemy_for_difficulty(self, difficulty):
        """Get appropriate enemy type for current difficulty in current stage."""
        if not self.current_stage:
            return "BasicEnemy"

        available = []
        for threshold, enemies in sorted(self.current_stage.enemy_types_available.items()):
            if difficulty >= threshold:
                available = enemies

        if not available:
            available = ["BasicEnemy"]

        return random.choice(available)
