
import math
from pycaw.pycaw import AudioUtilities


class VolumeController:

    def __init__(self):

        devices = AudioUtilities.GetSpeakers()
        self.volume = devices.EndpointVolume

        self.min_volume, self.max_volume, _ = (
            self.volume.GetVolumeRange()
        )

        self.current_percent = 0
        self.smoothing = 0.2

    def process(self, hand, frame_width=640, frame_height=480):

        thumb = hand.landmark[4]
        index = hand.landmark[8]

        x1 = thumb.x * frame_width
        y1 = thumb.y * frame_height

        x2 = index.x * frame_width
        y2 = index.y * frame_height

        distance = math.hypot(x2 - x1, y2 - y1)

        target_percent = (distance - 20) / (200 - 20) * 100
        target_percent = max(0, min(100, target_percent))

        self.current_percent += (
            target_percent - self.current_percent
        ) * self.smoothing

        volume_level = (
            self.min_volume
            + (self.current_percent / 100)
            * (self.max_volume - self.min_volume)
        )

        self.volume.SetMasterVolumeLevel(
            float(volume_level),
            None
        )

        return int(self.current_percent)
