
class GestureEngine:
    """
    Advanced gesture classification engine
    with consecutive-frame stability detection.
    """

    def __init__(self, stability_frames=5):

        self.current_gesture = "NO HAND"
        self.previous_gesture = "NO HAND"

        self.candidate_gesture = "NO HAND"
        self.stability_frames = stability_frames
        self.frame_count = 0

    @staticmethod
    def finger_is_up(hand, tip, pip):
        return hand[tip].y < hand[pip].y

    def classify(self, hand):

        if hand is None or len(hand) < 21:
            return "NO HAND"

        index_up = self.finger_is_up(hand, 8, 6)
        middle_up = self.finger_is_up(hand, 12, 10)
        ring_up = self.finger_is_up(hand, 16, 14)
        pinky_up = self.finger_is_up(hand, 20, 18)

        thumb_tip = hand[4]
        index_tip = hand[8]

        distance = (
            (thumb_tip.x - index_tip.x) ** 2
            + (thumb_tip.y - index_tip.y) ** 2
        ) ** 0.5

        if distance < 0.05:
            return "PINCH"

        elif all([index_up, middle_up, ring_up, pinky_up]):
            return "OPEN PALM"

        elif not any([index_up, middle_up, ring_up, pinky_up]):
            return "FIST"

        elif index_up and middle_up and not ring_up and not pinky_up:
            return "TWO FINGERS"

        elif index_up and not middle_up and not ring_up and not pinky_up:
            return "POINTING"

        return "UNKNOWN"

    def recognize(self, hand):

        detected = self.classify(hand)

        if detected == "NO HAND":
            self.reset()
            return self.current_gesture

        if detected == self.candidate_gesture:
            self.frame_count += 1

        else:
            self.candidate_gesture = detected
            self.frame_count = 1

        if self.frame_count >= self.stability_frames:

            if self.current_gesture != detected:
                self.previous_gesture = self.current_gesture

            self.current_gesture = detected

        return self.current_gesture

    def reset(self):

        self.previous_gesture = self.current_gesture
        self.current_gesture = "NO HAND"

        self.candidate_gesture = "NO HAND"
        self.frame_count = 0


if __name__ == "__main__":

    engine = GestureEngine()

    print("AIRCTRL Advanced Gesture Engine Ready!")
    print("Stability threshold:", engine.stability_frames, "frames")
