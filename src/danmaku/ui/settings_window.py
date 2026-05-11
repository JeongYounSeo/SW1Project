from pathlib import Path

from PySide6.QtWidgets import (
    QDialog,
    QFormLayout,
    QLineEdit,
    QComboBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ..config import Settings


class SettingsWindow(QDialog):
    def __init__(self, settings: Settings):
        super().__init__()
        self.settings = settings
        self.setWindowTitle("Danmaku AI Settings")
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout()
        form = QFormLayout()

        self.language_field = QComboBox()
        self.language_field.addItems(["ko", "ja"])
        self.language_field.setCurrentText(self.settings.comment_language)

        self.interval_field = QLineEdit(str(self.settings.capture_interval_seconds))
        self.threshold_field = QLineEdit(str(self.settings.change_threshold))
        self.cooldown_field = QLineEdit(str(self.settings.cooldown_seconds))
        self.short_count_field = QLineEdit(str(self.settings.short_comment_count))
        self.long_count_field = QLineEdit(str(self.settings.long_comment_count))
        self.speed_field = QLineEdit(str(self.settings.comment_speed))

        form.addRow("Comment language:", self.language_field)
        form.addRow("Capture interval (s):", self.interval_field)
        form.addRow("Change threshold:", self.threshold_field)
        form.addRow("Cooldown (s):", self.cooldown_field)
        form.addRow("Short comment count:", self.short_count_field)
        form.addRow("Long comment count:", self.long_count_field)
        form.addRow("Comment speed:", self.speed_field)

        save_button = QPushButton("Save")
        save_button.clicked.connect(self._save_settings)
        form.addRow(save_button)

        layout.addLayout(form)
        self.setLayout(layout)

    def _save_settings(self):
        self.settings.comment_language = self.language_field.currentText()
        self.settings.capture_interval_seconds = float(self.interval_field.text())
        self.settings.change_threshold = float(self.threshold_field.text())
        self.settings.cooldown_seconds = float(self.cooldown_field.text())
        self.settings.short_comment_count = int(self.short_count_field.text())
        self.settings.long_comment_count = int(self.long_count_field.text())
        self.settings.comment_speed = float(self.speed_field.text())
        self._write_env()
        self.accept()

    def _write_env(self):
        env_path = Path(".env")
        lines = [
            f"COMMENT_LANGUAGE={self.settings.comment_language}",
            f"CAPTURE_INTERVAL_SECONDS={self.settings.capture_interval_seconds}",
            f"CHANGE_THRESHOLD={self.settings.change_threshold}",
            f"COOLDOWN_SECONDS={self.settings.cooldown_seconds}",
            f"SHORT_COMMENT_COUNT={self.settings.short_comment_count}",
            f"LONG_COMMENT_COUNT={self.settings.long_comment_count}",
            f"COMMENT_SPEED={self.settings.comment_speed}",
        ]
        env_path.write_text("\n".join(lines), encoding="utf-8")
