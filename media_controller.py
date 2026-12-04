import time
import pyautogui


class MediaController:

    def __init__(self):

        self.last_action = ""
        self.last_action_time = 0
        self.cooldown = 1.2

        # Gesture stability
        self.candidate_action = ""
        self.stable_frames = 0
        self.required_frames = 5

    def finger_is_up(self, hand, tip, pip):

        return (
            hand.landmark[tip].y
            < hand.landmark[pip].y
        )

    def process(self, hand):

        thumb_up = (
            hand.landmark[4].x < hand.landmark[3].x
            and abs(
                hand.landmark[4].y - hand.landmark[3].y
            ) > 0.05
        )

        index_up = self.finger_is_up(hand, 8, 6)
        middle_up = self.finger_is_up(hand, 12, 10)
        ring_up = self.finger_is_up(hand, 16, 14)
        pinky_up = self.finger_is_up(hand, 20, 18)

        action = "NO ACTION"

        if thumb_up and not index_up and not middle_up:
            action = "PLAY / PAUSE"

        elif (
            index_up
            and not middle_up
            and not ring_up
            and not pinky_up
        ):
            action = "NEXT TRACK"

        elif (
            index_up
            and middle_up
            and not ring_up
            and not pinky_up
        ):
            action = "PREVIOUS TRACK"

        # Require the same action for consecutive frames
        if action == "NO ACTION":

            self.candidate_action = ""
            self.stable_frames = 0
            self.last_action = ""

            return action

        if action == self.candidate_action:
            self.stable_frames += 1

        else:
            self.candidate_action = action
            self.stable_frames = 1

        if self.stable_frames < self.required_frames:
            return "DETECTING GESTURE"

        # Apply cooldown
        current_time = time.time()

        if (
            action != self.last_action
            or current_time - self.last_action_time >= self.cooldown
        ):

            if action == "PLAY / PAUSE":
                pyautogui.press("playpause")

            elif action == "NEXT TRACK":
                pyautogui.press("nexttrack")

            elif action == "PREVIOUS TRACK":
                pyautogui.press("prevtrack")

            self.last_action = action
            self.last_action_time = current_time

        return action