import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication

from danmaku.config import Settings
from danmaku.overlay.overlay_window import OverlayWindow


def main():
    settings = Settings.load()
    app = QApplication([])
    overlay = OverlayWindow(settings)
    overlay.show()
    print("test overlay started")

    def add_dummy_comments():
        overlay.enqueue_comments([
            "대박", "와우", "진짜?", "좋아", "이거 미쳤다"
        ], is_long=False)
        overlay.enqueue_comments([
            "이 장면 기대된다.", "지금 분위기 진짜 대박이다."
        ], is_long=True)
        print("dummy comments sent to overlay")

    timer = QTimer()
    timer.timeout.connect(add_dummy_comments)
    timer.start(5000)
    add_dummy_comments()

    app.exec()


if __name__ == "__main__":
    main()
