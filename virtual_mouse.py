
import cv2
import mediapipe as mp
import pyautogui
import math
import numpy as np
import time

# Safety: prevent cursor from jumping to screen corners
pyautogui.FAILSAFE = True

# Screen dimensions
screen_width, screen_height = pyautogui.size()

# Camera dimensions
camera_width = 640
camera_height = 480

# Initialize MediaPipe
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

# Cursor smoothing
smoothening = 5

previous_x, previous_y = 0, 0
current_x, current_y = 0, 0

# Click control
last_click_time = 0
click_cooldown = 0.6

# Pinch threshold
pinch_threshold = 0.045

def distance(p1, p2):
    return math.sqrt(
        (p1.x - p2.x) ** 2 +
        (p1.y - p2.y) ** 2
    )


camera = cv2.VideoCapture(0)

camera.set(cv2.CAP_PROP_FRAME_WIDTH, camera_width)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, camera_height)

if not camera.isOpened():
    print("Cannot access webcam!")
    exit()

print("AIRCTRL VIRTUAL MOUSE")
print("Move index finger to move cursor.")
print("Pinch thumb and index to click.")
print("Press Q to quit.")
print("Move cursor to top-left corner for emergency stop.")

# Reduced control area for easier cursor mapping
frame_reduction = 100

with mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
) as hands:

    while True:

        success, frame = camera.read()

        if not success:
            break

        frame = cv2.flip(frame, 1)

        rgb = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        results = hands.process(rgb)

        if results.multi_hand_landmarks:

            hand = results.multi_hand_landmarks[0]
            landmarks = hand.landmark

            # Index fingertip
            index = landmarks[8]

            # Convert normalized coordinates to camera pixels
            x = int(index.x * camera_width)
            y = int(index.y * camera_height)

            # Draw control region
            cv2.rectangle(
                frame,
                (frame_reduction, frame_reduction),
                (camera_width - frame_reduction,
                 camera_height - frame_reduction),
                (255, 0, 255),
                2
            )

            # Map camera coordinates to screen coordinates
            target_x = np.interp(
                x,
                (frame_reduction,
                 camera_width - frame_reduction),
                (0, screen_width)
            )

            target_y = np.interp(
                y,
                (frame_reduction,
                 camera_height - frame_reduction),
                (0, screen_height)
            )

            # Smooth cursor movement
            current_x = previous_x + (
                target_x - previous_x
            ) / smoothening

            current_y = previous_y + (
                target_y - previous_y
            ) / smoothening

            # Check pinch gesture
            pinch = distance(
                landmarks[4],
                landmarks[8]
            )

            # Draw landmark connections
            mp_drawing.draw_landmarks(
                frame,
                hand,
                mp_hands.HAND_CONNECTIONS
            )

            # Move cursor only when not pinching
            if pinch >= pinch_threshold:

                pyautogui.moveTo(
                    int(current_x),
                    int(current_y)
                )

                cv2.putText(
                    frame,
                    "MOUSE MOVING",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 255, 0),
                    2
                )

            else:

                current_time = time.time()

                if current_time - last_click_time > click_cooldown:

                    print("Pinch detected - click simulation only")

                    last_click_time = current_time
                cv2.putText(
                    frame,
                    "LEFT CLICK",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 255, 255),
                    2
                )

            previous_x = current_x
            previous_y = current_y

        else:

            cv2.putText(
                frame,
                "NO HAND DETECTED",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 0, 255),
                2
            )

        cv2.imshow(
            "AIRCTRL PRO - VIRTUAL MOUSE",
            frame
        )

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

camera.release()
cv2.destroyAllWindows()

print("Virtual mouse stopped.")
