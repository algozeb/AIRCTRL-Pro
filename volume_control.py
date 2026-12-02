
import cv2
import mediapipe as mp
import math
import numpy as np

from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume



# -----------------------------
# INITIALIZE AUDIO CONTROLLER
# -----------------------------

devices = AudioUtilities.GetSpeakers()

volume = devices.EndpointVolume

min_volume, max_volume, _ = volume.GetVolumeRange()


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
print("     AIRCTRL PRO VOLUME")
print("--------------------------------")
print("Thumb + Index finger : Volume")
print("Move fingers apart   : Increase")
print("Bring fingers closer : Decrease")
print("Press Q              : Exit")
print("--------------------------------")


# -----------------------------
# MAIN LOOP
# -----------------------------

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

                # Thumb tip
                thumb = hand_landmarks.landmark[4]

                # Index finger tip
                index = hand_landmarks.landmark[8]

                h, w, _ = frame.shape

                x1, y1 = int(thumb.x * w), int(thumb.y * h)
                x2, y2 = int(index.x * w), int(index.y * h)

                # Distance between fingertips
                distance = math.hypot(x2 - x1, y2 - y1)

                # Convert distance into volume
                # Adjust these values if needed
                volume_percent = np.interp(
                    distance,
                    [20, 200],
                    [0, 100]
                )

                volume_percent = np.clip(
                    volume_percent,
                    0,
                    100
                )

                # Convert percentage to Windows volume level
                volume_level = np.interp(
                    volume_percent,
                    [0, 100],
                    [min_volume, max_volume]
                )

                volume.SetMasterVolumeLevel(
                    float(volume_level),
                    None
                )

                # Display fingertip markers
                cv2.circle(
                    frame,
                    (x1, y1),
                    10,
                    (255, 0, 255),
                    cv2.FILLED
                )

                cv2.circle(
                    frame,
                    (x2, y2),
                    10,
                    (255, 0, 255),
                    cv2.FILLED
                )

                cv2.line(
                    frame,
                    (x1, y1),
                    (x2, y2),
                    (0, 255, 0),
                    3
                )

                # Display volume percentage
                cv2.putText(
                    frame,
                    f"Volume: {int(volume_percent)}%",
                    (30, 60),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 255, 0),
                    2
                )

                # Volume bar
                bar_height = int(
                    np.interp(volume_percent, [0, 100], [350, 150])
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
                    cv2.FILLED
                )

        cv2.imshow("AIRCTRL PRO - Volume Control", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    cap.release()
    hands.close()
    cv2.destroyAllWindows()
