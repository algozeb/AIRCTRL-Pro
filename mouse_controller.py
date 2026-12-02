
import pyautogui
import math
import time


class VirtualMouseController:

    def __init__(self):

        self.screen_width, self.screen_height = pyautogui.size()

        self.smoothing = 5
        self.previous_x = 0
        self.previous_y = 0

        self.pinch_active = False
        self.pinch_start_time = 0

        self.dragging = False
        self.drag_delay = 0.5

        self.pinch_start_threshold = 0.035
        self.pinch_release_threshold = 0.055

        self.right_click_cooldown = 0.8
        self.last_right_click = 0
        self.previous_right_gesture = False

        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.02

    def finger_up(self, hand, tip, pip):

        return (
            hand.landmark[tip].y
            < hand.landmark[pip].y
        )

    def move_cursor(self, hand):

        index = hand.landmark[8]

        # Map the camera coordinates to screen coordinates.
        x = (index.x - 0.1) / 0.8 * self.screen_width
        y = (index.y - 0.1) / 0.8 * self.screen_height

        x = max(0, min(self.screen_width - 1, x))
        y = max(0, min(self.screen_height - 1, y))

        # Smooth cursor movement.
        current_x = (
            self.previous_x
            + (x - self.previous_x) / self.smoothing
        )

        current_y = (
            self.previous_y
            + (y - self.previous_y) / self.smoothing
        )

        self.previous_x = current_x
        self.previous_y = current_y

        pyautogui.moveTo(
            int(current_x),
            int(current_y)
        )

    def process(self, hand):

        thumb = hand.landmark[4]
        index = hand.landmark[8]

        distance = math.hypot(
            thumb.x - index.x,
            thumb.y - index.y
        )

        # Right-click gesture:
        # Index and middle fingers extended.
        index_up = self.finger_up(hand, 8, 6)
        middle_up = self.finger_up(hand, 12, 10)
        ring_up = self.finger_up(hand, 16, 14)
        pinky_up = self.finger_up(hand, 20, 18)

        right_gesture = (
            index_up
            and middle_up
            and not ring_up
            and not pinky_up
        )

        current_time = time.time()

        if (
            right_gesture
            and not self.previous_right_gesture
            and current_time - self.last_right_click
            >= self.right_click_cooldown
        ):

            pyautogui.rightClick()
            self.last_right_click = current_time

        self.previous_right_gesture = right_gesture

        # Move cursor.
        self.move_cursor(hand)

        # Pinch detection with separate start/release thresholds.
        if not self.pinch_active:

            if distance < self.pinch_start_threshold:

                self.pinch_active = True
                self.pinch_start_time = current_time

        elif distance > self.pinch_release_threshold:

            if self.dragging:

                pyautogui.mouseUp()
                self.dragging = False

            else:

                pyautogui.click()

            self.pinch_active = False

        # Start dragging after a long pinch.
        if (
            self.pinch_active
            and not self.dragging
            and current_time - self.pinch_start_time
            >= self.drag_delay
        ):

            pyautogui.mouseDown()
            self.dragging = True

        if self.dragging:
            return "DRAGGING"

        if self.pinch_active:
            return "PINCH"

        if right_gesture:
            return "RIGHT CLICK"

        return "MOUSE ACTIVE"

    def hand_lost(self):

        # Release mouse button if tracking is interrupted.
        if self.dragging:
            pyautogui.mouseUp()

        self.dragging = False
        self.pinch_active = False
        self.previous_right_gesture = False

    def stop(self):

        # Always release the mouse button on shutdown.
        pyautogui.mouseUp()

        self.dragging = False
        self.pinch_active = False
        self.previous_right_gesture = False
