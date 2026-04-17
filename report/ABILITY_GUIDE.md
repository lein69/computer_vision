# 🙌 Ability System - Quick Start Guide

## How to Use Abilities

### Step 1: Select Your Stage
Click START → Choose a stage → Click to select

### Step 2: Select 2 Abilities
You'll see the ability selection screen with 2 ability cards:

```
┌─────────────────────────────────────────┐
│          SELECT 2 ABILITIES             │
│                                         │
│  ┌──────────────┐  ┌──────────────┐     │
│  │ Holy Shield  │  │ Radiant Burst│     │
│  │   [Icon]     │  │   [Icon]     │     │
│  │              │  │              │     │
│  │  Hand Sign:  │  │  Hand Sign:  │     │
│  │  ✊  +  ✊    │  │  🖐️  +  🖐️   │     │
│  │  Both Fists  │  │  Both Palms  │     │
│  │  CD: 25s     │  │  CD: 20s     │     │
│  └──────────────┘  └──────────────┘     │
│                                         │
│         [CONFIRM]    [BACK]             │
└─────────────────────────────────────────┘
```

- **Click a card** to select/deselect it
- You must select **exactly 2 abilities**
- Click **CONFIRM** to proceed to game
- Click **BACK** to return to stage select

### Step 3: Play Game

**In-Game HUD** (Top Center):
```
┌──────────────┬──────────────┐
│ Holy Shield  │ Radiant Burst│
│ [========]   │   Ready!     │
│  12.5s left  │              │
│    Fists     │    Palms     │
└──────────────┴──────────────┘
```

**To Activate Abilities:**

1. **Holy Shield** 🛡️
   - Show **BOTH FISTS** ✊✊ to camera
   - Effect: Shield for 5s (80% damage reduction)
   - Cooldown: 25 seconds

2. **Radiant Burst** ☀️
   - Show **BOTH OPEN PALMS** 🖐️🖐️ to camera
   - Effect: AoE damage 150 radius, 50 damage
   - Cooldown: 20 seconds

**HUD States:**
- **Ready!** (green) → Can use now, show gesture
- **X.Xs left** (white) → On cooldown, wait
- **Empty** (gray) → No ability in this slot

## Tips
- Keep hands clearly visible to camera
- Hold gesture for 0.5s for reliable detection
- Cooldown starts immediately after activation
- Both hands must be visible for ability detection

## Adding More Abilities (For Devs)

Edit `game.py` → `__init__` → `self.available_abilities`:

```python
self.available_abilities = [
    {
        'name': 'Time Freeze',
        'description': 'Freeze enemies\nfor 5 seconds',
        'gesture': 'both_peace',
        'cooldown': 40,
        'color': (100, 200, 255),
    },
    # Add more here...
]
```

New gesture types supported:
- `both_fists` → ✊✊
- `both_open` → 🖐️🖐️
- `both_point` → ☝️☝️
- `both_peace` → ✌️✌️
- `fist_and_open` → ✊🖐️

---

**Run**: `python main.py`  
**Status**: ✅ Working
