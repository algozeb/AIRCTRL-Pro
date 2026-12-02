
import cv2
import mediapipe as mp
import pyautogui
import math
import time
import numpy as np

# -------------------------------
# AIRCTRL PRO - ADVANCED MOUSE
# -------------------------------

# Safety settings
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.02

screen_width, screen_height = pyautogui.size()

camera_width = 640
camera_height = 480

# Cursor smoothing
smoothening = 5
previous_x, previous_y = 0, 0

# Camera control region
frame_reduction = 100

# Gesture settings
pinch_threshold = 0.045
drag_delay = 0.5
right_click_cooldown = 0.8

# Gesture state
pinch_active = False
pinch_start_time = 0
dragging = False

right_gesture_previous = False
last_right_click = 0

# MediaPipe
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils


def calculate_distance(p1, p2):
    return math.sqrt(
        (p1.x - p2.x) ** 2 +
        (p1.y - p2.y) ** 2
    )


def is_two_finger_gesture(landmarks):

    index_open = landmarks[8].y < landmarks[6].y
    middle_open = landmarks[12].y < landmarks[10].y
    ring_closed = landmarks[16].y > landmarks[14].y
    pinky_closed = landmarks[20].y > landmarks[18].y

    return (
        index_open
        and middle_open
        and ring_closed
        and pinky_closed
    )


camera = cv2.VideoCapture(0)

camera.set(cv2.CAP_PROP_FRAME_WIDTH, camera_width)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, camera_height)

if not camera.isOpened():
    print("ERROR: Webcam unavailable.")
    raise SystemExit

print("--------------------------------")
print("       AIRCTRL PRO MOUSE        ")
print("--------------------------------")
print("Index finger : Move cursor")
print("Short pinch  : Left click")
print("Long pinch   : Drag and drop")
print("Two fingers  : Right click")
print("Press Q      : Exit")
print("Top-left screen corner: Emergency stop")
print("--------------------------------")

try:

    with mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7
    ) as hands:

        while True:

            success, frame = camera.read()

            if not success:
                print("Camera frame unavailable.")
                break

            frame = cv2.flip(frame, 1)

            rgb = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2RGB
            )

            results = hands.process(rgb)

            status = "SHOW YOUR HAND"

            if results.multi_hand_landmarks:

                hand = results.multi_hand_landmarks[0]
                landmarks = hand.landmark

                # -------------------------------
                # CURSOR MOVEMENT
                # -------------------------------

                index = landmarks[8]

                x = int(index.x * camera_width)
                y = int(index.y * camera_height)

                target_x = np.interp(
                    x,
                    (frame_reduction,
                     camera_width - frame_reduction),
                    (0, screen_width - 1)
                )

                target_y = np.interp(
                    y,
                    (frame_reduction,
                     camera_height - frame_reduction),
                    (0, screen_height - 1)
                )

                current_x = previous_x + (
                    target_x - previous_x
                ) / smoothening

                current_y = previous_y + (
                    target_y - previous_y
                ) / smoothening

                pyautogui.moveTo(
                    int(current_x),
                    int(current_y)
                )

                previous_x = current_x
                previous_y = current_y

                # -------------------------------
                # PINCH DETECTION
                # -------------------------------

                pinch_distance = calculate_distance(
                    landmarks[4],
                    landmarks[8]
                )

                pinch_now = pinch_distance < pinch_threshold

                if pinch_now and not pinch_active:

                    pinch_active = True
                    pinch_start_time = time.monotonic()

                if pinch_now and pinch_active:

                    pinch_duration = (
                        time.monotonic() - pinch_start_time
                    )

                    if pinch_duration >= drag_delay:

                        if not dragging:

                            pyautogui.mouseDown()
                            dragging = True

                        status = "DRAGGING"

                    else:

                        status = "PINCH DETECTED"

                elif not pinch_now and pinch_active:

                    # Release an active drag
                    if dragging:

                        pyautogui.mouseUp()
                        dragging = False

                        status = "DRAG RELEASED"

                    else:

                        # Short pinch = left click
                        pyautogui.click()
                        status = "LEFT CLICK"

                    pinch_active = False

                # -------------------------------
                # RIGHT CLICK
                # -------------------------------

                two_fingers = is_two_finger_gesture(
                    landmarks
                )

                current_time = time.monotonic()

                if (
                    two_fingers
                    and not right_gesture_previous
                    and not pinch_active
                    and not dragging
                    and current_time - last_right_click
                    > right_click_cooldown
                ):

                    pyautogui.rightClick()

                    last_right_click = current_time
                    status = "RIGHT CLICK"

                right_gesture_previous = two_fingers

                # Draw hand landmarks
                mp_drawing.draw_landmarks(
                    frame,
                    hand,
                    mp_hands.HAND_CONNECTIONS
                )

                # Draw control region
                cv2.rectangle(
                    frame,
                    (frame_reduction, frame_reduction),
                    (
                        camera_width - frame_reduction,
                        camera_height - frame_reduction
                    ),
                    (255, 0, 255),
                    2
                )

            else:

                # Never leave a mouse button held
                if dragging:
                    pyautogui.mouseUp()

                dragging = False
                pinch_active = False
                right_gesture_previous = False

            # Display status
            cv2.putText(
                frame,
                "AIRCTRL: " + status,
                (15, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.75,
                (0, 255, 0),
                2
            )

            cv2.imshow(
                "AIRCTRL PRO - ADVANCED VIRTUAL MOUSE",
                frame
            )

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

finally:

    # Release mouse button if needed
    if dragging:
        pyautogui.mouseUp()

    camera.release()
    cv2.destroyAllWindows()

    print("AIRCTRL Virtual Mouse stopped.")
