
import cv2
import mediapipe as mp
import pyautogui
import time


# -----------------------------
# INITIALIZE MEDIAPIPE
# -----------------------------

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)


# -----------------------------
# OPEN WEBCAM
# -----------------------------

cap = cv2.VideoCapture(0)
cap.set(3, 640)
cap.set(4, 480)

print("--------------------------------")
print("     AIRCTRL PRO MEDIA")
print("--------------------------------")
print("Thumb up       : Play / Pause")
print("Index finger   : Next track")
print("Two fingers    : Previous track")
print("Fist           : No action")
print("Press Q        : Exit")
print("--------------------------------")


last_action = ""
last_action_time = 0
cooldown = 1.2


def finger_is_up(hand, tip, pip):
    return hand.landmark[tip].y < hand.landmark[pip].y


try:
    while cap.isOpened():

        success, frame = cap.read()

        if not success:
            print("Camera not detected.")
            break

        frame = cv2.flip(frame, 1)

        rgb_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        results = hands.process(rgb_frame)

        action = "NO ACTION"

        if results.multi_hand_landmarks:

            for hand in results.multi_hand_landmarks:

                mp_draw.draw_landmarks(
                    frame,
                    hand,
                    mp_hands.HAND_CONNECTIONS
                )

                thumb_up = (
                    hand.landmark[4].x < hand.landmark[3].x
                    and abs(hand.landmark[4].y - hand.landmark[3].y) > 0.05
                )

                index_up = finger_is_up(hand, 8, 6)
                middle_up = finger_is_up(hand, 12, 10)
                ring_up = finger_is_up(hand, 16, 14)
                pinky_up = finger_is_up(hand, 20, 18)

                current_time = time.time()

                # Thumb gesture: Play/Pause
                if thumb_up and not index_up and not middle_up:
                    action = "PLAY / PAUSE"

                    if (
                        action != last_action
                        or current_time - last_action_time > cooldown
                    ):
                        pyautogui.press("playpause")
                        last_action_time = current_time
                        last_action = action

                # Index finger only: Next track
                elif (
                    index_up
                    and not middle_up
                    and not ring_up
                    and not pinky_up
                ):
                    action = "NEXT TRACK"

                    if (
                        action != last_action
                        or current_time - last_action_time > cooldown
                    ):
                        pyautogui.press("nexttrack")
                        last_action_time = current_time
                        last_action = action

                # Index + middle: Previous track
                elif index_up and middle_up and not ring_up and not pinky_up:
                    action = "PREVIOUS TRACK"

                    if (
                        action != last_action
                        or current_time - last_action_time > cooldown
                    ):
                        pyautogui.press("prevtrack")
                        last_action_time = current_time
                        last_action = action

                else:
                    last_action = ""

        cv2.putText(
            frame,
            f"Action: {action}",
            (30, 60),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            (0, 255, 0),
            2
        )

        cv2.imshow("AIRCTRL PRO - Media Control", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    cap.release()
    hands.close()
    cv2.destroyAllWindows()
