import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Tuple

from dotenv import load_dotenv


@dataclass
class Settings:
    capture_interval_seconds: float = 2.0
    change_threshold: float = 8.0
    cooldown_seconds: float = 5.0
    comment_language: str = "ko"
    short_comment_count: int = 10
    long_comment_count: int = 2
    overlay_enabled: bool = True
    overlay_opacity: float = 0.9
    comment_speed: float = 1.0
    comment_font_size: int = 24
    comment_opacity: float = 0.85
    target_region: Optional[Tuple[int, int, int, int]] = None
    dialogue_region: Optional[Tuple[int, int, int, int]] = None
    api_model_name: str = "gpt-4o-mini"
    api_key: Optional[str] = None
    overlay_color: str = "#FFFFFF"
    overlay_background_alpha: float = 0.0

    @classmethod
    def load(cls, env_path: str = ".env") -> "Settings":
        load_dotenv(env_path)
        return cls(
            capture_interval_seconds=cls._get_float("CAPTURE_INTERVAL_SECONDS", 2.0),
            change_threshold=cls._get_float("CHANGE_THRESHOLD", 8.0),
            cooldown_seconds=cls._get_float("COOLDOWN_SECONDS", 5.0),
            comment_language=cls._get_language("COMMENT_LANGUAGE", "ko"),
            short_comment_count=cls._get_int("SHORT_COMMENT_COUNT", 10),
            long_comment_count=cls._get_int("LONG_COMMENT_COUNT", 2),
            overlay_enabled=cls._get_bool("OVERLAY_ENABLED", True),
            overlay_opacity=cls._get_float("OVERLAY_OPACITY", 0.9),
            comment_speed=cls._get_float("COMMENT_SPEED", 1.0),
            comment_font_size=cls._get_int("COMMENT_FONT_SIZE", 24),
            comment_opacity=cls._get_float("COMMENT_OPACITY", 0.85),
            target_region=cls._get_region("TARGET_REGION"),
            dialogue_region=cls._get_region("DIALOGUE_REGION"),
            api_model_name=os.getenv("API_MODEL_NAME", "gpt-4o-mini"),
            api_key=os.getenv("API_KEY"),
            overlay_color=os.getenv("OVERLAY_COLOR", "#FFFFFF"),
            overlay_background_alpha=cls._get_float("OVERLAY_BACKGROUND_ALPHA", 0.0),
        )

    @staticmethod
    def _get_bool(name: str, default: bool) -> bool:
        value = os.getenv(name)
        if value is None or value.strip() == "":
            return default
        return value.strip().lower() in {"1", "true", "yes", "on"}

    @staticmethod
    def _get_int(name: str, default: int) -> int:
        value = os.getenv(name)
        if value is None or value.strip() == "":
            return default
        try:
            return int(value.strip())
        except ValueError:
            return default

    @staticmethod
    def _get_float(name: str, default: float) -> float:
        value = os.getenv(name)
        if value is None or value.strip() == "":
            return default
        try:
            return float(value.strip())
        except ValueError:
            return default

    @staticmethod
    def _get_language(name: str, default: str) -> str:
        value = os.getenv(name, default).strip().lower()
        if value not in {"ko", "ja"}:
            raise ValueError("COMMENT_LANGUAGE must be 'ko' or 'ja'")
        return value

    @staticmethod
    def _parse_region_value(value: str) -> Optional[Tuple[int, int, int, int]]:
        if value is None or value.strip() == "":
            return None
        text = value.strip().replace("(", "").replace(")", "")
        separators = [",", ";", " "]
        for sep in separators:
            if sep in text:
                parts = [part.strip() for part in text.split(sep) if part.strip()]
                if len(parts) == 4:
                    try:
                        return tuple(int(part) for part in parts)
                    except ValueError:
                        break
        raise ValueError("Region must be four integers: x,y,width,height")

    @classmethod
    def _get_region(cls, name: str) -> Optional[Tuple[int, int, int, int]]:
        value = os.getenv(name)
        return cls._parse_region_value(value) if value is not None else None
