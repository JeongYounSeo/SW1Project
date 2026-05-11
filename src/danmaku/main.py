import threading

from PySide6.QtWidgets import QApplication

from .api.llm_client import LLMClient
from .capture.capture_service import CaptureService
from .config import Settings
from .detection.screen_change_detector import ScreenChangeDetector
from .overlay.overlay_window import OverlayWindow
from .ui.settings_window import SettingsWindow


class DanmakuApplication:
    def __init__(self):
        self.settings = Settings.load()
        print("settings loaded")
        self.app = QApplication([])
        self.capture_service = CaptureService(self.settings.target_region)
        self.detector = ScreenChangeDetector(
            threshold=self.settings.change_threshold,
            cooldown_seconds=self.settings.cooldown_seconds,
        )
        self.llm_client = LLMClient(self.settings)
        self.previous_summary = ""
        self.overlay = OverlayWindow(self.settings)
        self._running = False
        self._lock = threading.Lock()

    def run(self):
        self.overlay.show()
        print("overlay started")
        self._show_settings_dialog()
        self._start_capture_loop()
        self.app.exec()

    def _show_settings_dialog(self):
        dialog = SettingsWindow(self.settings)
        dialog.exec()

    def _start_capture_loop(self):
        from PySide6.QtCore import QTimer

        timer = QTimer()
        timer.timeout.connect(self._capture_cycle)
        timer.start(int(self.settings.capture_interval_seconds * 1000))
        print("capture started")

    def _capture_cycle(self):
        if self._lock.locked():
            return
        frame = self.capture_service.capture()
        changed = self.detector.has_changed(frame)
        print(f"diff score: {self.detector.last_diff:.2f}")
        print(f"changed: {changed}")
        print(f"cooldown active: {self.detector.is_cooldown_active()}")
        if not changed:
            return
        worker = threading.Thread(target=self._process_frame, args=(frame,), daemon=True)
        worker.start()

    def _process_frame(self, frame):
        with self._lock:
            ocr_text = self._extract_ocr(frame)
            try:
                response = self.llm_client.generate_comments(
                    screenshot=frame,
                    previous_summary=self.previous_summary,
                    ocr_text=ocr_text,
                    settings=self.settings,
                )
            except Exception as exc:
                print(f"LLM call failed: {exc}")
                return
            self.previous_summary = response.summary
            self.overlay.enqueue_comments(response.comments, is_long=False)
            self.overlay.enqueue_comments(response.long_comments, is_long=True)

    def _extract_ocr(self, frame):
        if self.settings.dialogue_region:
            x, y, width, height = self.settings.dialogue_region
            frame = frame[y : y + height, x : x + width]
        return ""


if __name__ == "__main__":
    DanmakuApplication().run()
