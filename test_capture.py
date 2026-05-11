import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from danmaku.capture.capture_service import CaptureService
import cv2


def main():
    capture_service = CaptureService(None)
    frame = capture_service.capture()
    if frame is None:
        print("Failed to capture screen")
        return
    output_path = Path("test_capture.png")
    success = cv2.imwrite(str(output_path), frame[:, :, ::-1])
    if success:
        print(f"Saved current capture to {output_path}")
    else:
        print("Failed to save screenshot")


if __name__ == "__main__":
    main()
