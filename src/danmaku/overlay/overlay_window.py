import ctypes
import random
import queue
import sys
from dataclasses import dataclass
from typing import List

from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QFont, QFontMetrics, QPainter, QPainterPath, QPen, QColor
from PySide6.QtWidgets import QWidget

from ..config import Settings


@dataclass
class DanmakuItem:
    text: str
    x: float
    y: float
    speed: float
    color: QColor
    font: QFont
    outline_color: QColor


class OverlayWindow(QWidget):
    def __init__(self, settings: Settings):
        super().__init__()
        self.settings = settings
        self.comment_queue: queue.Queue = queue.Queue()
        self.comments: List[DanmakuItem] = []

        self.setWindowFlags(
            Qt.WindowStaysOnTopHint
            | Qt.FramelessWindowHint
            | Qt.Tool
            | Qt.WindowTransparentForInput
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setWindowOpacity(self.settings.overlay_opacity)

        screen = self.screen() or self.window().screen()
        if screen is not None:
            geometry = screen.geometry()
        else:
            geometry = self.geometry()
        self.setGeometry(geometry)
        self._make_click_through()

        self.timer = QTimer(self)
        self.timer.setInterval(16)
        self.timer.timeout.connect(self._on_frame)
        self.timer.start()

    def _make_click_through(self):
        if sys.platform.startswith("win"):
            hwnd = int(self.winId())
            WS_EX_LAYERED = 0x80000
            WS_EX_TRANSPARENT = 0x20
            GWL_EXSTYLE = -20
            exstyle = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, exstyle | WS_EX_LAYERED | WS_EX_TRANSPARENT)

    def enqueue_comments(self, texts: List[str], is_long: bool = False):
        self.comment_queue.put((texts, is_long))

    def _on_frame(self):
        self._drain_queue()
        self._update_positions()
        self.update()

    def _drain_queue(self):
        while not self.comment_queue.empty():
            try:
                texts, is_long = self.comment_queue.get_nowait()
            except queue.Empty:
                return
            speed = self.settings.comment_speed * (0.5 if is_long else 1.0)
            for text in texts:
                self._add_comment(text, speed)

    def _add_comment(self, text: str, speed: float):
        font = QFont("Segoe UI", self.settings.comment_font_size)
        y_range = max(24, self.height() - self.settings.comment_font_size)
        y = random.randint(10, y_range)
        item = DanmakuItem(
            text=text,
            x=float(self.width()),
            y=float(y),
            speed=speed,
            color=QColor(self.settings.overlay_color),
            font=font,
            outline_color=QColor(0, 0, 0, int(255 * self.settings.comment_opacity)),
        )
        self.comments.append(item)

    def _update_positions(self):
        alive = []
        for item in self.comments:
            item.x -= item.speed * 5.0
            if item.x + self._text_width(item) > 0:
                alive.append(item)
        self.comments = alive

    def paintEvent(self, event):
        painter = QPainter(self)
        for item in self.comments:
            painter.setFont(item.font)
            path = QPainterPath()
            path.addText(item.x, item.y, item.font, item.text)
            painter.setPen(QPen(item.outline_color, 3, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            painter.drawPath(path)
            painter.setPen(QPen(item.color))
            painter.drawPath(path)

    def _text_width(self, item: DanmakuItem) -> float:
        font = getattr(item, "font", None)
        if font is None:
            font = QFont()
        metrics = QFontMetrics(font)
        return float(metrics.horizontalAdvance(item.text))
