
import math
import screen_brightness_control as sbc


class BrightnessController:

    def __init__(self):

        try:
            self.current_brightness = sbc.get_brightness()[0]
            self.last_brightness = self.current_brightness

            print(
                "Current brightness:",
                self.current_brightness
            )

        except Exception as error:
            raise RuntimeError(
                f"Brightness initialization failed: {error}"
            )

    def process(self, hand, frame_width=640, frame_height=480):

        thumb = hand.landmark[4]
        index = hand.landmark[8]

        x1 = thumb.x * frame_width
        y1 = thumb.y * frame_height

        x2 = index.x * frame_width
        y2 = index.y * frame_height

        distance = math.hypot(x2 - x1, y2 - y1)

        brightness = int(
            max(0, min(100, (distance - 20) / 180 * 100))
        )

        if abs(brightness - self.last_brightness) >= 2:

            try:
                sbc.set_brightness(brightness)
                self.last_brightness = brightness

            except Exception as error:
                raise RuntimeError(
                    f"Brightness update failed: {error}"
                )

        self.current_brightness = brightness

        return brightness
