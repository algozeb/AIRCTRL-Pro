
import cv2
import mediapipe as mp
import math

# Initialize MediaPipe
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

# Function to calculate distance
def calculate_distance(point1, point2):

    return math.sqrt(
        (point1.x - point2.x) ** 2 +
        (point1.y - point2.y) ** 2
    )


# Function to classify hand gestures
def recognize_gesture(hand):

    landmarks = hand.landmark

    # Check finger extension using fingertip and PIP joint
    index_open = landmarks[8].y < landmarks[6].y
    middle_open = landmarks[12].y < landmarks[10].y
    ring_open = landmarks[16].y < landmarks[14].y
    pinky_open = landmarks[20].y < landmarks[18].y

    # Thumb and index distance
    pinch_distance = calculate_distance(
        landmarks[4],
        landmarks[8]
    )

    # Identify gestures
    if pinch_distance < 0.05:
        return "PINCH"

    elif all([
        index_open,
        middle_open,
        ring_open,
        pinky_open
    ]):
        return "OPEN PALM"

    elif not any([
        index_open,
        middle_open,
        ring_open,
        pinky_open
    ]):
        return "FIST"

    elif (
        index_open and
        middle_open and
        not ring_open and
        not pinky_open
    ):
        return "TWO FINGERS"

    elif (
        index_open and
        not middle_open and
        not ring_open and
        not pinky_open
    ):
        return "INDEX POINTING"

    return "UNKNOWN"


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

    print("AIRCTRL Gesture Recognition Started!")
    print("Press Q to exit.")

    while True:

        success, frame = camera.read()

        if not success:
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

                gesture = recognize_gesture(hand_landmarks)

                mp_drawing.draw_landmarks(
                    frame,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS
                )

        # Display gesture
        cv2.putText(
            frame,
            "GESTURE: " + gesture,
            (20, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )

        cv2.imshow(
            "AIRCTRL PRO - GESTURE RECOGNITION",
            frame
        )

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break


camera.release()
cv2.destroyAllWindows()

print("Gesture recognition stopped.")
