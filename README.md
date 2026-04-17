# Vampire Survivors - Hand Gesture Control
## Computer Vision Course Project

A Vampire Survivors-style survival game controlled by hand gestures through webcam, built for Computer Vision course.

## 📋 Features

- ✅ Real-time hand gesture recognition
- ✅ Multiple enemy types with increasing difficulty
- ✅ Auto-firing weapon system
- ✅ XP collection and level-up system
- ✅ Shield ability
- ✅ Score tracking and survival timer
- ✅ Camera preview overlay

## 🎮 Controls

### Hand Gestures (via Webcam)

| Gesture | Action |
|---------|--------|
| 🖐️ Open Palm (4-5 fingers) | Move player in hand direction |
| ☝️ Point (1 finger) | Aim/shoot direction |
| ✊ Fist (0 fingers) | Activate shield |
| ✌️ Peace Sign (2 fingers) | Pause/Resume game |

### Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `P` | Pause/Resume |
| `C` | Toggle camera preview |
| `ESC` | Quit game |
| `R` | Restart (when game over) |

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- Webcam (built-in or external)
- Windows/Mac/Linux

### Setup Steps

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Verify installation:**
   ```bash
   python -c "import cv2; import mediapipe; import pygame; print('All libraries installed!')"
   ```

## 🎯 How to Play

1. **Start the game:**
   ```bash
   python main.py
   ```

2. **Position your hand** in front of the webcam

3. **Use open palm gesture** to move your character around the map

4. **Survive** as long as possible against waves of enemies

5. **Collect XP orbs** dropped by defeated enemies to level up

6. **Level up** to increase your stats and get stronger

## 🏗️ Project Structure

```
VS/
├── main.py                      # Application entry point
├── requirements.txt             # Python dependencies
├── README.md                    # This file
├── hand_landmarker.task         # MediaPipe hand detection model
├── generate_sprites.py          # Generate base sprites
├── generate_stage_sprites.py    # Generate stage-specific sprites
│
├── src/                         # Source code
│   ├── core/                    # Core game systems
│   │   ├── game.py              # Main game engine
│   │   ├── input_manager.py     # Input handling (keyboard, mouse, gestures)
│   │   └── renderer.py          # Rendering & UI system
│   │
│   ├── entities/                # Game entities
│   │   ├── player.py            # Player character class
│   │   ├── enemy.py             # Enemy classes & spawner (19 types)
│   │   └── weapon.py            # Weapon & projectile system (12 weapons)
│   │
│   └── systems/                 # Game subsystems
│       ├── build_system.py      # Build progression (DPS/Tank)
│       ├── hand_detector.py     # Computer vision hand detection
│       ├── evolution.py         # Weapon evolution system (11 evolutions)
│       ├── boss_system.py       # Boss spawning (5 bosses)
│       ├── treasure_chest.py    # Treasure chest rewards (3 types)
│       ├── damage_numbers.py    # Floating damage text
│       ├── stage_items.py       # Special map items (11 items)
│       ├── character_system.py  # Playable characters (8 characters)
│       ├── arcana_system.py     # Tarot card system (22 cards)
│       ├── powerup_system.py    # Permanent upgrades (13 upgrades)
│       └── stage_system.py      # Multi-stage system (5 stages)
│
├── tools/                       # Development tools
│   └── generate_sprites.py      # Sprite generator
│
└── sprites/                     # Game assets (pixel art)
    ├── player.png               # Player sprite sheet
    ├── enemy_*.png              # Legacy enemy sprites (fallback)
    ├── xp_orb.png               # XP orb sprite
    ├── stage_1/                 # Mad Forest - Vampire enemies
    │   ├── enemy_vampire_basic.png
    │   ├── enemy_vampire_bat.png
    │   ├── enemy_vampire_lord.png
    │   └── enemy_vampire_swarm.png
    ├── stage_2/                 # Inlaid Library - Undead enemies
    │   ├── enemy_skeleton.png
    │   ├── enemy_zombie.png
    │   ├── enemy_ghost.png
    │   └── enemy_mummy.png
    ├── stage_3/                 # Dairy Plant - Monster enemies
    │   ├── enemy_werewolf.png
    │   ├── enemy_demon.png
    │   ├── enemy_shadow.png
    │   └── enemy_harpy.png
    ├── stage_4/                 # Gallo Tower - Magic enemies
    │   ├── enemy_witch.png
    │   ├── enemy_golem.png
    │   ├── enemy_banshee.png
    │   └── enemy_lizardman.png
    └── stage_5/                 # Bone Zone - Elite enemies
        ├── enemy_cultist.png
        └── enemy_revenant.png
```

## 📚 Technical Details

### Hand Detection

The game uses **MediaPipe** for hand tracking and landmark detection:

- **21 hand landmarks** are detected
- **Finger counting** algorithm determines gesture type
- **Normalized coordinates** (0-1) for position tracking

### Game Mechanics

- **Procedural enemy spawning** with scaling difficulty
- **Auto-targeting** weapons system
- **Camera follow** with smoothing
- **Collision detection** for projectiles and enemies

### Performance

- **Target FPS:** 60
- **Hand detection:** 30 FPS
- **Minimum requirements:** 4GB RAM, dual-core CPU

## 🎨 Game Elements

### Enemy Types

1. **Basic Enemy** (Red) - Standard slow enemy, 20 HP
2. **Fast Enemy** (Orange) - Quick but weak, 10 HP
3. **Tank Enemy** (Purple) - Slow but tough, 80 HP
4. **Swarming Enemy** (Yellow) - Small and numerous, 5 HP

### Weapons

- **Magic Wand** - Initial weapon, balanced stats
- **Fireball** - Area damage, slower fire rate
- **Ice Shard** - Fast projectiles, lower damage
- **Lightning Orb** - Medium speed, good damage

## 🔧 Customization

### Adjust Difficulty

Edit `enemy.py` to modify:
- `spawn_interval`: How often enemies spawn
- `max_enemies`: Maximum enemies on screen
- Enemy stats (HP, speed, damage)

### Change Player Stats

Edit `player.py` to modify:
- `speed`: Player movement speed
- `max_health`: Starting health
- `xp_to_next_level`: XP requirements

### Add New Weapons

Create new weapon classes in `weapon.py` following the existing pattern.

## 🐛 Troubleshooting

### Camera not working
- Ensure no other application is using the webcam
- Try changing camera index in `game.py`: `cv2.VideoCapture(0)` → `cv2.VideoCapture(1)`

### Hand not detected
- Ensure good lighting
- Keep hand within camera view
- Adjust `min_detection_confidence` in `hand_detector.py`

### Low FPS
- Close other applications
- Reduce screen resolution in `main.py`
- Update graphics drivers

## 📝 Grading Notes

This project demonstrates:

✅ **Computer Vision**: Real-time hand detection and gesture recognition  
✅ **Object-Oriented Design**: Modular class-based architecture  
✅ **Game Development**: Complete game loop with state management  
✅ **Human-Computer Interaction**: Novel control scheme using CV  

## 📄 License

This project is created for educational purposes as part of a Computer Vision course.

## 👨‍💻 Author

Created for Computer Vision Course - [Dang Quoc An - KHMT17-01]

---

**Dai Nam University🎓**
