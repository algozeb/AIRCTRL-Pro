
import cv2
import mediapipe as mp

# Initialize MediaPipe
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

# Initialize webcam
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Webcam unavailable!")
    exit()

# Configure hand detection
with mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=2,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
) as hands:

    print("AIRCTRL: Hand tracking started!")
    print("Show your hand to the camera.")
    print("Press Q to exit.")

    while True:

        success, frame = camera.read()

        if not success:
            print("Camera frame unavailable.")
            break

        # Mirror camera
        frame = cv2.flip(frame, 1)

        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        # Detect hands
        results = hands.process(rgb_frame)

        # Draw detected landmarks
        if results.multi_hand_landmarks:

            for hand_landmarks in results.multi_hand_landmarks:

                mp_drawing.draw_landmarks(
                    frame,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS
                )

            cv2.putText(
                frame,
                "HAND DETECTED",
                (20, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )

        else:
            cv2.putText(
                frame,
                "NO HAND DETECTED",
                (20, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 0, 255),
                2
            )

        # Display result
        cv2.imshow("AIRCTRL PRO - HAND TRACKING", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

camera.release()
cv2.destroyAllWindows()

print("AIRCTRL hand tracking stopped.")
