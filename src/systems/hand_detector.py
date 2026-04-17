import cv2
import mediapipe as mp
import numpy as np


class HandDetector:
    """
    Hand gesture detection module for game control.
    Recognizes different hand gestures to control the game.
    Compatible with MediaPipe >= 0.10.14 (new Vision Task API)
    """

    def __init__(self, static_image_mode=False, max_num_hands=2, min_detection_confidence=0.7):
        # Initialize MediaPipe Hand Landmarker using new API
        BaseOptions = mp.tasks.BaseOptions
        HandLandmarker = mp.tasks.vision.HandLandmarker
        HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
        VisionRunningMode = mp.tasks.vision.RunningMode
        
        options = HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path='hand_landmarker.task'),
            running_mode=VisionRunningMode.IMAGE,
            num_hands=max_num_hands,
            min_hand_detection_confidence=min_detection_confidence,
            min_hand_presence_confidence=min_detection_confidence,
            min_tracking_confidence=min_detection_confidence
        )
        self.landmarker = HandLandmarker.create_from_options(options)
        
        # Gesture states
        self.gesture = "none"
        self.hand_position = None
        self.finger_count = 0

    def detect_hand(self, frame):
        """
        Detect hand and recognize gesture from camera frame.

        Returns:
            dict: Contains gesture type, hand position, and finger count
        """
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        
        # Detect hand landmarks
        result = self.landmarker.detect(mp_image)
        
        gesture_data = {
            "gesture": "none",
            "position": None,
            "finger_count": 0,
            "hands": []  # List of all detected hands
        }

        if result.hand_landmarks:
            hands_list = []
            for idx, hand_landmarks in enumerate(result.hand_landmarks):
                # Get hand landmarks
                landmarks = []
                for lm in hand_landmarks:
                    landmarks.append((lm.x, lm.y, lm.z))

                # Count extended fingers
                finger_count = self._count_fingers(landmarks)

                # Recognize gesture based on finger count
                gesture = self._recognize_gesture(finger_count)

                # Get hand center position (wrist landmark)
                hand_center = (landmarks[0][0], landmarks[0][1])

                hand_data = {
                    "gesture": gesture,
                    "position": hand_center,
                    "finger_count": finger_count,
                    "landmarks": landmarks,
                }
                hands_list.append(hand_data)

                # Draw landmarks on frame
                self._draw_landmarks(frame, result.hand_landmarks[idx])

            # Return all hands for two-hand detection
            gesture_data["hands"] = hands_list

            # For backward compatibility, use first hand
            if hands_list:
                gesture_data["gesture"] = hands_list[0]["gesture"]
                gesture_data["position"] = hands_list[0]["position"]
                gesture_data["finger_count"] = hands_list[0]["finger_count"]

        return gesture_data
    
    def _draw_landmarks(self, frame, hand_landmarks):
        """Draw hand landmarks on frame manually."""
        h, w, _ = frame.shape
        
        # Draw connections
        connections = [
            (0, 1), (1, 2), (2, 3), (3, 4),  # Thumb
            (0, 5), (5, 6), (6, 7), (7, 8),  # Index
            (5, 9), (9, 10), (10, 11), (11, 12),  # Middle
            (9, 13), (13, 14), (14, 15), (15, 16),  # Ring
            (13, 17), (17, 18), (18, 19), (19, 20),  # Pinky
            (0, 17)  # Palm
        ]
        
        for connection in connections:
            pt1 = hand_landmarks[connection[0]]
            pt2 = hand_landmarks[connection[1]]
            x1, y1 = int(pt1.x * w), int(pt1.y * h)
            x2, y2 = int(pt2.x * w), int(pt2.y * h)
            cv2.line(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        
        # Draw landmarks
        for lm in hand_landmarks:
            x, y = int(lm.x * w), int(lm.y * h)
            cv2.circle(frame, (x, y), 5, (0, 0, 255), -1)

    def _count_fingers(self, landmarks):
        """
        Count number of extended fingers.

        Args:
            landmarks: List of (x, y, z) coordinates for hand landmarks

        Returns:
            int: Number of extended fingers (0-5)
        """
        finger_count = 0

        # Finger tip indices: Thumb(4), Index(8), Middle(12), Ring(16), Pinky(20)
        # Finger PIP indices: Thumb(3), Index(6), Middle(10), Ring(14), Pinky(18)
        finger_tips = [4, 8, 12, 16, 20]
        finger_pips = [3, 6, 10, 14, 18]

        for tip_idx, pip_idx in zip(finger_tips, finger_pips):
            # For thumb, check x coordinate (different for left/right hand)
            if tip_idx == 4:
                # Simplified thumb detection
                if landmarks[tip_idx][1] < landmarks[pip_idx][1]:
                    finger_count += 1
            else:
                # Check if finger tip is higher than PIP joint (lower y value)
                if landmarks[tip_idx][1] < landmarks[pip_idx][1]:
                    finger_count += 1

        return finger_count

    def _recognize_gesture(self, finger_count):
        """
        Recognize gesture based on finger count.

        Gesture mapping:
        - 0 fingers (fist): Shield mode
        - 1 finger (point): Aim/shoot direction
        - 2 fingers (peace): DISABLED (temporarily for testing)
        - 3 fingers: Special ability
        - 4-5 fingers (open palm): Move mode
        """
        if finger_count == 0:
            return "shield"
        elif finger_count == 1:
            return "point"
        elif finger_count == 2:
            return "none"  # DISABLED: was "pause"
        elif finger_count == 3:
            return "special"
        elif finger_count >= 4:
            return "move"
        else:
            return "none"

    def get_movement_vector(self, position, screen_center):
        """
        Calculate movement vector from hand position relative to screen center.

        Args:
            position: (x, y) normalized hand position (0-1)
            screen_center: (x, y) normalized screen center (0.5, 0.5)

        Returns:
            tuple: (dx, dy) movement vector
        """
        if position is None:
            return (0, 0)

        dx = position[0] - screen_center[0]
        dy = position[1] - screen_center[1]

        # Normalize vector
        magnitude = np.sqrt(dx**2 + dy**2)
        if magnitude > 0.05:  # Dead zone
            dx /= magnitude
            dy /= magnitude

        return (dx, dy)

    def release(self):
        """Release hand detection resources."""
        self.landmarker.close()
