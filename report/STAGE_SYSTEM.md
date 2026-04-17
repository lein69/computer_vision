# 🗺️ Stage System - Multiple Maps

## Overview
Game now has **5 stages** with different enemies, backgrounds, and bosses!

## Stage Flow
```
Main Menu → Click START → Stage Select → Choose Stage → Play!
```

---

## 🌲 Stage 1: Mad Forest (Unlocked by default)
**Theme**: Dark forest where vampires roam

**Background**: Dark green tiles  
**Starting Enemies**: Vampires (from sprites)  
**Boss**: Skeleton King

**Enemy Progression**:
- Difficulty 1: Vampires only
- Difficulty 3: Vampires, Vampire Bats, Thralls
- Difficulty 6+: All vampire types + Vampire Lords

**Perfect for**: Beginners - uses original sprite enemies

---

## 📚 Stage 2: Inlaid Library (Unlock by surviving 10 min in Mad Forest)
**Theme**: Ancient library haunted by undead

**Background**: Dark purple tiles  
**Starting Enemies**: Skeletons, Zombies  
**Boss**: Vampire Lord

**Enemy Progression**:
- Difficulty 1: Skeletons, Zombies
- Difficulty 4: +Ghosts
- Difficulty 7+: +Mummies

**Features**: Undead-themed enemies

---

## 🏭 Stage 3: Dairy Plant (Unlock by surviving 15 min in Inlaid Library)
**Theme**: Corrupted factory filled with monsters

**Background**: Dark brown tiles  
**Starting Enemies**: Werewolves, Shadows  
**Boss**: Demon

**Enemy Progression**:
- Difficulty 1: Werewolves, Shadows
- Difficulty 4: +Demons
- Difficulty 7+: +Harpies

**Features**: Fast and aggressive enemies

---

## 🗼 Stage 4: Gallo Tower (Unlock by surviving 20 min in Dairy Plant)
**Theme**: Tall tower with powerful enemies

**Background**: Dark blue tiles  
**Starting Enemies**: Witches, Lizardmen  
**Boss**: Golem

**Enemy Progression**:
- Difficulty 1: Witches, Lizardmen
- Difficulty 4: +Banshees
- Difficulty 7+: +Cultists

**Features**: Magic and ranged enemies

---

## 💀 Stage 5: Bone Zone (Unlock by surviving 25 min in Gallo Tower)
**Theme**: Land of the dead - ALL enemies appear!

**Background**: Very dark gray tiles  
**Starting Enemies**: All types mixed  
**Bosses**: ALL 5 bosses randomly

**Enemy Progression**:
- Difficulty 1: Basic + Skeletons + Shadows
- Difficulty 3: +Vampires, Bats, Zombies, Ghosts
- Difficulty 6: +Tanks, Werewolves, Witches, Demons, Harpies
- Difficulty 10: +Golems, Banshees, Mummies, Lizardmen
- Difficulty 15: +Cultists, Revenants

**Features**: Ultimate challenge with all 19 enemy types!

---

## 🎮 How Stages Work

### Enemy Selection
Each stage has its own **enemy pool** - only enemies from that pool will spawn.

```python
# Example: Mad Forest only spawns vampire enemies
Mad Forest enemies:
- BasicEnemy (Vampire)
- FastEnemy (Vampire Bat)
- TankEnemy (Vampire Lord)
- SwarmingEnemy (Vampire Thrall)

# Inlaid Library spawns undead enemies
Inlaid Library enemies:
- SkeletonEnemy
- ZombieEnemy
- GhostEnemy
- MummyEnemy
```

### Stage-Specific Backgrounds
Each stage has unique tile colors:
- **Mad Forest**: Green-gray (118, 116, 113)
- **Inlaid Library**: Purple-gray
- **Dairy Plant**: Brown-gray
- **Gallo Tower**: Blue-gray
- **Bone Zone**: Dark gray

### Boss Progression
Each stage has specific bosses:
- Mad Forest → Skeleton King
- Inlaid Library → Vampire Lord
- Dairy Plant → Demon
- Gallo Tower → Golem
- Bone Zone → All bosses randomly

---

## 🔓 Unlocking Stages

Stages unlock progressively:
1. **Mad Forest** - Unlocked from start
2. **Inlaid Library** - Survive 10 minutes in Mad Forest
3. **Dairy Plant** - Survive 15 minutes in Inlaid Library
4. **Gallo Tower** - Survive 20 minutes in Dairy Plant
5. **Bone Zone** - Survive 25 minutes in Gallo Tower

*(Currently all stages are unlocked for testing)*

---

## 📊 Stage Comparison

| Stage | Enemies | Boss | Difficulty | Background |
|-------|---------|------|------------|------------|
| Mad Forest | 4 (Vampires) | Skeleton King | ⭐ | Green |
| Inlaid Library | 4 (Undead) | Vampire Lord | ⭐⭐ | Purple |
| Dairy Plant | 4 (Monsters) | Demon | ⭐⭐⭐ | Brown |
| Gallo Tower | 4 (Magic) | Golem | ⭐⭐⭐⭐ | Blue |
| Bone Zone | 18 (All) | All 5 | ⭐⭐⭐⭐⭐ | Dark |

---

## 🎯 Stage Selection UI

**Menu Flow**:
1. Click **START** button on main menu
2. See **Stage Select** screen with 5 cards
3. Each card shows:
   - Stage name
   - Description
   - Enemy types
   - Boss name
   - Background color preview
4. Click a stage to start game
5. Locked stages show 🔒 icon

---

## 🔄 Integration with Game

**Stage Manager** coordinates everything:
```python
stage_manager = StageManager()
stage_manager.select_stage("Mad Forest")

# Enemy spawner uses stage
enemy_spawner = EnemySpawner(width, height, stage_manager=stage_manager)

# Renderer uses stage colors
renderer.draw_game_world(objects, stage=stage_manager.current_stage)
```

**During gameplay**:
- Background tiles match stage theme
- Only stage-specific enemies spawn
- Boss matches stage
- Stage name shown in HUD (future)

---

## 🚀 Future Enhancements

- [ ] Show stage name in HUD
- [ ] Stage-specific items/drops
- [ ] Stage completion tracking
- [ ] Stage high scores
- [ ] Stage music/themes
- [ ] More stages (Cappella Magna, etc.)
- [ ] Hyper modes for each stage

---

**Total Stages**: 5  
**Total Unique Enemies**: 19  
**Total Bosses**: 5  
**Stage Select UI**: ✅ Implemented  
**Stage-based Enemy Spawning**: ✅ Implemented  
**Stage-specific Backgrounds**: ✅ Implemented
