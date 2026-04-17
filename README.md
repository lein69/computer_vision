# Vampire Survivors - Điều khiển bằng Cử chỉ Tay
## Đồ án môn học Thị giác máy tính

Một trò chơi hành động sinh tồn lấy cảm hứng từ Vampire Survivors, được điều khiển hoàn toàn bằng cử chỉ tay thông qua Webcam. Dự án sử dụng Python, Pygame và MediaPipe để nhận diện hành động của người chơi.

## 📋 Tính năng nổi bật

- ✅ **Điều khiển bằng tay (Hand Gesture)**: Sử dụng webcam để di chuyển, tấn công và kích hoạt kỹ năng đặc biệt.
- ✅ **Hệ thống 5 Màn chơi**: Mad Forest, Inlaid Library, Dairy Plant, Gallo Tower và Bone Zone với kẻ thù và môi trường riêng biệt.
- ✅ **Kỹ năng đặc biệt (Abilities)**: Hệ thống kỹ năng mạnh mẽ như Domain Expansion, Shadow Clone, Radiant Burst và Holy Shield.
- ✅ **Hệ thống Boss**: Boss xuất hiện định kỳ mỗi 3 phút với cơ chế chiến đấu theo giai đoạn (Phases).
- ✅ **Nâng cấp vĩnh viễn (Power-ups)**: Hệ thống tiến trình cho phép người chơi dùng tiền vàng thu thập được để nâng cấp chỉ số nhân vật.
- ✅ **Tối ưu hóa hiệu suất**: Sử dụng texture nền gạch thay vì vẽ hình học giúp game chạy mượt mà ở 60 FPS.

## 🎮 Cách điều khiển

### Cử chỉ tay (Qua Webcam)

| Cử chỉ | Hành động |
|:---:|---|
| 🖐️ **Lòng bàn tay mở** | Di chuyển nhân vật theo hướng của tay |
| ☝️ **Chỉ 1 ngón tay** | Định hướng bắn của vũ khí |
| ✊ **Nắm đấm** | Kích hoạt Khiên thánh (Holy Shield) |
| ✌️ **Dấu Peace (2 ngón)** | Tạm dừng hoặc Tiếp tục trò chơi |
| 👐 **Kết hợp hai tay** | Kích hoạt các kỹ năng tối thượng (Shadow Clone, Domain Expansion...) |

### Phím tắt bàn phím

| Phím | Hành động |
|:---:|---|
| `Q`, `E`, `R` | Kích hoạt kỹ năng ở các ô tương ứng |
| `P` | Tạm dừng/Tiếp tục |
| `C` | Bật/Tắt khung hiển thị Camera |
| `ESC` | Thoát hoặc quay về Menu |
| `R` | Chơi lại khi thua trận |

## 🚀 Cài đặt và Khởi chạy

### Yêu cầu hệ thống

- Python 3.8 trở lên.
- Webcam (tích hợp hoặc rời).

### Các bước thiết lập

1. **Cài đặt các thư viện phụ thuộc:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Kiểm tra cài đặt:**
   ```bash
   python -c "import cv2; import mediapipe; import pygame; print('All libraries installed!')"
   ```

3. **Khởi động trò chơi:**
   ```bash
   python main.py
   ```

## 🏗️ Cấu trúc dự án

```
VS/
├── main.py                      # Application entry point
├── requirements.txt             # Python dependencies
├── README.md                    # This file
├── hand_landmarker.task         # MediaPipe hand detection model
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
├── tools/                       # Development & Generation tools
│   ├── generate_sprites.py      # Base sprite generator
│   ├── generate_stage_sprites.py# Stage enemy sprite generator
│   └── generate_boss_sprites.py # Boss sprite generator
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

## 📚 Chi tiết kỹ thuật

### Nhận diện bàn tay

Trò chơi sử dụng **MediaPipe** để theo dõi bàn tay và nhận diện các điểm mốc:

- Nhận diện **21 điểm mốc** trên bàn tay.
- Thuật toán **đếm ngón tay** xác định loại cử chỉ.
- Sử dụng **tọa độ chuẩn hóa** (0-1) để theo dõi vị trí.

### Cơ chế trò chơi

- **Tạo kẻ thù theo quy trình** với độ khó tăng dần.
- Hệ thống vũ khí **tự động nhắm mục tiêu**.
- **Camera đi theo nhân vật** với hiệu ứng làm mượt.
- **Phát hiện va chạm** giữa đạn và kẻ thù.

### Hiệu suất

- **FPS mục tiêu:** 60.
- **Nhận diện tay:** 30 FPS.
- **Cấu hình tối thiểu:** 4GB RAM, CPU lõi kép.

## 🎨 Các yếu tố trong trò chơi

### Các loại kẻ thù

1. **Kẻ thù cơ bản** (Đỏ) - Kẻ thù tiêu chuẩn, tốc độ chậm, 20 HP.
2. **Kẻ thù nhanh** (Cam) - Nhanh nhưng yếu, 10 HP.
3. **Kẻ thù chống chịu** (Tím) - Chậm nhưng máu trâu, 80 HP.
4. **Kẻ thù bầy đàn** (Vàng) - Nhỏ và đông đảo, 5 HP.

### Vũ khí

- **Gậy phép** - Vũ khí khởi đầu, chỉ số cân bằng.
- **Quả cầu lửa** - Sát thương diện rộng, tốc độ bắn chậm hơn.
- **Mảnh băng** - Đạn bay nhanh, sát thương thấp hơn.
- **Quả cầu sét** - Tốc độ trung bình, sát thương tốt.

## 🔧 Tùy chỉnh

### Điều chỉnh độ khó

Chỉnh sửa file `enemy.py` để thay đổi:
- `spawn_interval`: Tần suất kẻ thù xuất hiện.
- `max_enemies`: Số lượng kẻ thù tối đa trên màn hình.
- Chỉ số kẻ thù (HP, tốc độ, sát thương).

### Thay đổi chỉ số người chơi

Chỉnh sửa file `player.py` để thay đổi:
- `speed`: Tốc độ di chuyển của người chơi.
- `max_health`: Máu khởi điểm.
- `xp_to_next_level`: Yêu cầu kinh nghiệm để lên cấp.

### Thêm vũ khí mới

Tạo các lớp vũ khí mới trong file `weapon.py` theo mẫu có sẵn.

## 🐛 Xử lý sự cố

### Camera không hoạt động
- Đảm bảo không có ứng dụng nào khác đang sử dụng webcam.
- Thử thay đổi chỉ số camera trong file `game.py`: `cv2.VideoCapture(0)` → `cv2.VideoCapture(1)`.

### Không nhận diện được tay
- Đảm bảo điều kiện ánh sáng tốt.
- Giữ tay trong tầm nhìn của camera.
- Điều chỉnh `min_detection_confidence` trong file `hand_detector.py`.

### FPS thấp
- Đóng các ứng dụng khác.
- Giảm độ phân giải màn hình trong file `main.py`.
- Cập nhật trình điều khiển đồ họa (Driver).

## 📝 Ghi chú chấm điểm

Dự án này thể hiện:

✅ **Thị giác máy tính**: Nhận diện bàn tay và cử chỉ trong thời gian thực.
✅ **Thiết kế hướng đối tượng**: Kiến trúc dựa trên lớp theo mô-đun.
✅ **Phát triển trò chơi**: Vòng lặp trò chơi hoàn chỉnh với quản lý trạng thái.
✅ **Tương tác người - máy**: Cơ chế điều khiển mới lạ sử dụng CV.

## 📄 Bản quyền

Dự án này được tạo ra cho mục đích giáo dục như một phần của khóa học Thị giác máy tính.

## 👨‍💻 Tác giả

Được thực hiện cho môn Thị giác máy tính - [Đặng Quốc An - KHMT17-01]

---

**Trường Đại học Đại Nam 🎓**
