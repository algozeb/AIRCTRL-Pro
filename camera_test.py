
import cv2

# Initialize the webcam
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("ERROR: Webcam could not be accessed.")
    exit()

print("AIRCTRL PRO")
print("Camera initialized successfully!")
print("Press Q to close the camera.")

while True:

    # Capture a frame
    success, frame = camera.read()

    if not success:
        print("ERROR: Unable to capture frame.")
        break

    # Mirror the video
    frame = cv2.flip(frame, 1)

    # Display project name
    cv2.putText(
        frame,
        "AIRCTRL PRO - CAMERA TEST",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 255, 255),
        2
    )

    # Display webcam feed
    cv2.imshow("AIRCTRL PRO", frame)

    # Press Q to exit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Release webcam
camera.release()
cv2.destroyAllWindows()

print("AIRCTRL camera stopped.")
