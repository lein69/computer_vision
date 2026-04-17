"""
Two-Hand Gesture Detector - Detects complex two-hand combinations.
"""


class TwoHandGestureDetector:
    """Detects two-hand gesture combinations."""

    def __init__(self):
        self.gesture = "none"
        self.confidence = 0

    def detect(self, hand_data):
        """
        Detect two-hand gesture.

        Args:
            hand_data: List of hand data from HandDetector
                      Each item: {"gesture": "...", "position": (x, y), "finger_count": N}

        Returns:
            str: Detected two-hand gesture or "none"
        """
        if not hand_data or len(hand_data) < 2:
            self.gesture = "none"
            self.confidence = 0
            return "none"

        # Get both hands
        left_gesture = hand_data[0].get("gesture", "none")
        right_gesture = hand_data[1].get("gesture", "none")

        # Both Fists → Holy Shield
        if left_gesture == "shield" and right_gesture == "shield":
            self.gesture = "both_fists"
            self.confidence = 0.9
            return "both_fists"

        # Both Open Palms → Radiant Burst
        if left_gesture == "move" and right_gesture == "move":
            self.gesture = "both_open"
            self.confidence = 0.9
            return "both_open"

        # Fist + Open → Dash (future)
        if (left_gesture == "shield" and right_gesture == "move") or \
           (left_gesture == "move" and right_gesture == "shield"):
            self.gesture = "fist_and_open"
            self.confidence = 0.7
            return "fist_and_open"

        # Both Point → Dual Beam (future)
        if left_gesture == "point" and right_gesture == "point":
            self.gesture = "both_point"
            self.confidence = 0.8
            return "both_point"

        # Both Peace → Time Freeze (future)
        if left_gesture == "pause" and right_gesture == "pause":
            self.gesture = "both_peace"
            self.confidence = 0.8
            return "both_peace"

        self.gesture = "none"
        self.confidence = 0
        return "none"
