
import cv2
import mediapipe as mp
import pyautogui

from PySide6.QtCore import QThread, Signal
from PySide6.QtGui import QImage

from mouse_controller import VirtualMouseController
from volume_controller import VolumeController
from brightness_controller import BrightnessController
from media_controller import MediaController
from gesture_engine import GestureEngine


class CameraWorker(QThread):

    frame_ready = Signal(QImage)
    tracking_status = Signal(str)
    gesture_status = Signal(str)
    error_occurred = Signal(str)

    def __init__(self, camera_index=0):
        super().__init__()

        self.camera_index = camera_index
        self.running = False

        # Initialize controllers
        self.mouse_controller = VirtualMouseController()
        self.volume_controller = VolumeController()
        self.brightness_controller = BrightnessController()
        self.media_controller = MediaController()

        # Initialize gesture engine
        self.gesture_engine = GestureEngine()

        # Mode states
        self.mouse_enabled = False
        self.volume_enabled = False
        self.brightness_enabled = False
        self.media_enabled = False

    # ---------------------------------
    # MODE CONTROL
    # ---------------------------------

    def set_mouse_enabled(self, enabled):

        self.mouse_enabled = enabled
        self.volume_enabled = False
        self.brightness_enabled = False
        self.media_enabled = False

        self.gesture_status.emit(
            "VIRTUAL MOUSE ACTIVE" if enabled else "NO ACTIVE GESTURE"
        )

        if not enabled:
            self.mouse_controller.hand_lost()

    def set_volume_enabled(self, enabled):

        self.volume_enabled = enabled
        self.mouse_enabled = False
        self.brightness_enabled = False
        self.media_enabled = False

        self.mouse_controller.hand_lost()

        self.gesture_status.emit(
            "VOLUME CONTROL ACTIVE" if enabled else "NO ACTIVE GESTURE"
        )

    def set_brightness_enabled(self, enabled):

        self.brightness_enabled = enabled
        self.mouse_enabled = False
        self.volume_enabled = False
        self.media_enabled = False

        self.mouse_controller.hand_lost()

        self.gesture_status.emit(
            "BRIGHTNESS CONTROL ACTIVE" if enabled else "NO ACTIVE GESTURE"
        )

    def set_media_enabled(self, enabled):

        self.media_enabled = enabled
        self.mouse_enabled = False
        self.volume_enabled = False
        self.brightness_enabled = False

        self.mouse_controller.hand_lost()

        self.gesture_status.emit(
            "MEDIA CONTROL ACTIVE" if enabled else "NO ACTIVE GESTURE"
        )

    # ---------------------------------
    # CONTROLLER ERROR HANDLING
    # ---------------------------------

    def handle_controller_error(self, mode, error):

        if mode == "VOLUME":
            self.volume_enabled = False

        elif mode == "BRIGHTNESS":
            self.brightness_enabled = False

        elif mode == "MEDIA":
            self.media_enabled = False

        elif mode == "MOUSE":
            self.mouse_enabled = False

            try:
                self.mouse_controller.stop()
            except Exception:
                pass

        message = f"{mode} CONTROL ERROR: {error}"

        self.error_occurred.emit(message)
        self.tracking_status.emit(message)
        self.gesture_status.emit(f"{mode} CONTROL DISABLED")

    # ---------------------------------
    # CAMERA THREAD
    # ---------------------------------

    def run(self):

        self.running = True

        cap = cv2.VideoCapture(self.camera_index)
        hands = None

        if not cap.isOpened():

            cap.release()

            self.error_occurred.emit(
                "Unable to open webcam."
            )

            self.running = False
            self.tracking_status.emit("CAMERA STOPPED")
            self.gesture_status.emit("SYSTEM INACTIVE")
            return

        try:

            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

            mp_hands = mp.solutions.hands
            mp_draw = mp.solutions.drawing_utils

            hands = mp_hands.Hands(
                max_num_hands=1,
                min_detection_confidence=0.7,
                min_tracking_confidence=0.7
            )

            while self.running:

                success, frame = cap.read()

                if not success:

                    self.error_occurred.emit(
                        "Unable to read webcam frame."
                    )

                    break

                frame = cv2.flip(frame, 1)

                status = "SEARCHING FOR HAND"
                gesture = "NO HAND DETECTED"

                rgb_frame = cv2.cvtColor(
                    frame,
                    cv2.COLOR_BGR2RGB
                )

                results = hands.process(rgb_frame)

                # ---------------------------------
                # HAND DETECTED
                # ---------------------------------

                if results.multi_hand_landmarks:

                    hand = results.multi_hand_landmarks[0]

                    mp_draw.draw_landmarks(
                        frame,
                        hand,
                        mp_hands.HAND_CONNECTIONS
                    )

                    recognized_gesture = (
                        self.gesture_engine.recognize(
                            hand.landmark
                        )
                    )

                    status = "HAND DETECTED"
                    gesture = recognized_gesture

                    # ---------------------------------
                    # VOLUME CONTROL
                    # ---------------------------------

                    if self.volume_enabled:

                        try:

                            volume_percent = (
                                self.volume_controller.process(
                                    hand,
                                    frame.shape[1],
                                    frame.shape[0]
                                )
                            )

                            status = (
                                f"VOLUME CONTROL: {volume_percent}%"
                            )

                            gesture = (
                                f"VOLUME LEVEL: {volume_percent}%"
                            )

                        except Exception as error:

                            self.handle_controller_error(
                                "VOLUME",
                                error
                            )

                            status = "VOLUME CONTROL ERROR"
                            gesture = "VOLUME CONTROL DISABLED"

                    # ---------------------------------
                    # BRIGHTNESS CONTROL
                    # ---------------------------------

                    elif self.brightness_enabled:

                        try:

                            brightness_percent = (
                                self.brightness_controller.process(
                                    hand,
                                    frame.shape[1],
                                    frame.shape[0]
                                )
                            )

                            status = (
                                f"BRIGHTNESS CONTROL: "
                                f"{brightness_percent}%"
                            )

                            gesture = (
                                f"BRIGHTNESS LEVEL: "
                                f"{brightness_percent}%"
                            )

                        except Exception as error:

                            self.handle_controller_error(
                                "BRIGHTNESS",
                                error
                            )

                            status = "BRIGHTNESS CONTROL ERROR"
                            gesture = "BRIGHTNESS CONTROL DISABLED"

                    # ---------------------------------
                    # MEDIA CONTROL
                    # ---------------------------------

                    elif self.media_enabled:

                        try:

                            media_action = (
                                self.media_controller.process(hand)
                            )

                            status = (
                                f"MEDIA CONTROL: {media_action}"
                            )

                            gesture = media_action

                        except Exception as error:

                            self.handle_controller_error(
                                "MEDIA",
                                error
                            )

                            status = "MEDIA CONTROL ERROR"
                            gesture = "MEDIA CONTROL DISABLED"

                    # ---------------------------------
                    # VIRTUAL MOUSE
                    # ---------------------------------

                    elif self.mouse_enabled:

                        try:

                            mouse_status = (
                                self.mouse_controller.process(hand)
                            )

                            status = mouse_status
                            gesture = mouse_status

                        except pyautogui.FailSafeException:

                            self.mouse_controller.stop()
                            self.mouse_enabled = False

                            status = "MOUSE SAFETY STOP"
                            gesture = "SAFETY STOP ACTIVATED"

                            self.error_occurred.emit(
                                "Mouse safety stop activated."
                            )

                        except Exception as error:

                            self.handle_controller_error(
                                "MOUSE",
                                error
                            )

                            status = "MOUSE CONTROL ERROR"
                            gesture = "MOUSE CONTROL DISABLED"

                    self.tracking_status.emit(status)
                    self.gesture_status.emit(gesture)

                # ---------------------------------
                # NO HAND DETECTED
                # ---------------------------------

                else:

                    self.gesture_engine.recognize(None)

                    status = "SEARCHING FOR HAND"
                    gesture = "NO HAND DETECTED"

                    self.tracking_status.emit(status)
                    self.gesture_status.emit(gesture)

                    if self.mouse_enabled:
                        self.mouse_controller.hand_lost()

                # ---------------------------------
                # CAMERA PREVIEW STATUS
                # ---------------------------------

                if (
                    self.volume_enabled
                    or self.brightness_enabled
                    or self.media_enabled
                    or self.mouse_enabled
                ):

                    cv2.putText(
                        frame,
                        status,
                        (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 255, 0),
                        2
                    )

                else:

                    cv2.putText(
                        frame,
                        gesture,
                        (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 255, 0),
                        2
                    )

                # ---------------------------------
                # CONVERT FRAME FOR PYSIDE6
                # ---------------------------------

                rgb_display = cv2.cvtColor(
                    frame,
                    cv2.COLOR_BGR2RGB
                )

                height, width, channels = rgb_display.shape

                image = QImage(
                    rgb_display.data,
                    width,
                    height,
                    channels * width,
                    QImage.Format.Format_RGB888
                ).copy()

                self.frame_ready.emit(image)

        except Exception as error:

            self.error_occurred.emit(
                f"Camera processing error: {error}"
            )

        finally:

            self.running = False

            try:
                self.mouse_controller.stop()
            except Exception as error:
                self.error_occurred.emit(
                    f"Mouse cleanup error: {error}"
                )

            if hands is not None:
                try:
                    hands.close()
                except Exception as error:
                    self.error_occurred.emit(
                        f"Hand tracking cleanup error: {error}"
                    )

            cap.release()

            self.tracking_status.emit("CAMERA STOPPED")
            self.gesture_status.emit("SYSTEM INACTIVE")

    # ---------------------------------
    # STOP CAMERA
    # ---------------------------------

    def stop(self):

        self.running = False
        self.wait()
