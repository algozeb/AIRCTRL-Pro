
import cv2
import mediapipe as mp

from gesture_engine import GestureEngine


# Initialize MediaPipe
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

# Initialize our Gesture Engine
gesture_engine = GestureEngine()


# Initialize webcam
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Webcam unavailable!")
    exit()


with mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
) as hands:

    print("AIRCTRL PRO Advanced Gesture Recognition Started!")
    print("-----------------------------------------------")
    print("Available gestures:")
    print("1. OPEN PALM")
    print("2. FIST")
    print("3. PINCH")
    print("4. TWO FINGERS")
    print("5. POINTING")
    print("-----------------------------------------------")
    print("Press Q to exit.")

    while True:

        success, frame = camera.read()

        if not success:
            print("Unable to read webcam frame.")
            break

        frame = cv2.flip(frame, 1)

        rgb_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        results = hands.process(rgb_frame)

        gesture = "NO HAND DETECTED"

        if results.multi_hand_landmarks:

            for hand_landmarks in results.multi_hand_landmarks:

                # Use our central Gesture Engine
                gesture = gesture_engine.recognize(
                    hand_landmarks.landmark
                )

                # Draw hand landmarks
                mp_drawing.draw_landmarks(
                    frame,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS
                )

        else:

            gesture_engine.recognize(None)

        # Display recognized gesture
        cv2.putText(
            frame,
            "GESTURE: " + gesture,
            (20, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        # Display system name
        cv2.putText(
            frame,
            "AIRCTRL PRO - GESTURE ENGINE",
            (20, 90),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (255, 255, 255),
            1
        )

        cv2.imshow(
            "AIRCTRL PRO - ADVANCED GESTURE RECOGNITION",
            frame
        )

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break


camera.release()
cv2.destroyAllWindows()

print("AIRCTRL Gesture Recognition Stopped.")
