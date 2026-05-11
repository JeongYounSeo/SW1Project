from typing import Optional, Tuple

import mss
import numpy as np


class CaptureService:
    def __init__(self, target_region: Optional[Tuple[int, int, int, int]] = None):
        self.target_region = target_region
        self._sct = mss.mss()

    def capture(self) -> np.ndarray:
        monitor = self._build_monitor()
        image = self._sct.grab(monitor)
        frame = np.array(image)
        if frame.shape[2] == 4:
            frame = frame[:, :, :3]
        return frame[:, :, ::-1].copy()

    def _build_monitor(self):
        if self.target_region:
            x, y, width, height = self.target_region
            return {
                "left": x,
                "top": y,
                "width": width,
                "height": height,
            }
        return self._sct.monitors[0]
