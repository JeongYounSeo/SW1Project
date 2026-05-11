import time
from typing import Optional

import cv2
import numpy as np


class ScreenChangeDetector:
    def __init__(self, threshold: float = 8.0, cooldown_seconds: float = 5.0):
        self.threshold = threshold
        self.cooldown_seconds = cooldown_seconds
        self._previous_frame: Optional[np.ndarray] = None
        self._last_change = 0.0
        self.last_diff: float = 0.0

    def has_changed(self, current_frame: np.ndarray) -> bool:
        if current_frame is None:
            self.last_diff = 0.0
            return False

        current_gray = self._prepare_frame(current_frame)
        if self._previous_frame is None:
            self._previous_frame = current_gray
            self._last_change = time.time()
            self.last_diff = 0.0
            return True

        self.last_diff = 0.0
        if time.time() - self._last_change < self.cooldown_seconds:
            return False

        diff = cv2.absdiff(self._previous_frame, current_gray)
        mean_diff = float(np.mean(diff))
        self.last_diff = mean_diff
        changed = mean_diff >= self.threshold

        if changed:
            self._previous_frame = current_gray
            self._last_change = time.time()

        return changed

    def is_cooldown_active(self) -> bool:
        return time.time() - self._last_change < self.cooldown_seconds

    def _prepare_frame(self, frame: np.ndarray) -> np.ndarray:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        height, width = gray.shape
        target_width = 320
        scale = target_width / float(max(width, 1))
        resized = cv2.resize(
            gray,
            (target_width, max(1, int(round(height * scale)))),
            interpolation=cv2.INTER_AREA,
        )
        return resized
