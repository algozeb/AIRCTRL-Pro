
import cv2
import mediapipe as mp
import math
import numpy as np
import screen_brightness_control as sbc


# -----------------------------
# INITIALIZE BRIGHTNESS
# -----------------------------

try:
    current_brightness = sbc.get_brightness()[0]
    print("Current brightness:", current_brightness)

except Exception as error:
    print("Brightness initialization failed:", error)
    raise SystemExit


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
print("   AIRCTRL PRO BRIGHTNESS")
print("--------------------------------")
print("Thumb + Index : Control brightness")
print("Move apart    : Increase")
print("Move closer   : Decrease")
print("Press Q       : Exit")
print("--------------------------------")


last_brightness = -1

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

        if results.multi_hand_landmarks:

            for hand_landmarks in results.multi_hand_landmarks:

                mp_draw.draw_landmarks(
                    frame,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS
                )

                thumb = hand_landmarks.landmark[4]
                index = hand_landmarks.landmark[8]

                h, w, _ = frame.shape

                x1, y1 = int(thumb.x * w), int(thumb.y * h)
                x2, y2 = int(index.x * w), int(index.y * h)

                distance = math.hypot(x2 - x1, y2 - y1)

                brightness = int(
                    np.interp(distance, [20, 200], [0, 100])
                )

                brightness = max(0, min(100, brightness))

                # Avoid repeatedly sending identical values
                if abs(brightness - last_brightness) >= 2:
                    try:
                        sbc.set_brightness(brightness)
                        last_brightness = brightness

                    except Exception as error:
                        print("Brightness update failed:", error)

                cv2.circle(frame, (x1, y1), 10, (255, 0, 255), -1)
                cv2.circle(frame, (x2, y2), 10, (255, 0, 255), -1)

                cv2.line(
                    frame,
                    (x1, y1),
                    (x2, y2),
                    (0, 255, 0),
                    3
                )

                cv2.putText(
                    frame,
                    f"Brightness: {brightness}%",
                    (30, 60),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9,
                    (0, 255, 0),
                    2
                )

                bar_height = int(
                    np.interp(brightness, [0, 100], [350, 150])
                )

                cv2.rectangle(
                    frame,
                    (560, 150),
                    (590, 350),
                    (255, 255, 255),
                    2
                )

                cv2.rectangle(
                    frame,
                    (560, bar_height),
                    (590, 350),
                    (0, 255, 0),
                    -1
                )

        cv2.imshow("AIRCTRL PRO - Brightness Control", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    cap.release()
    hands.close()
    cv2.destroyAllWindows()
