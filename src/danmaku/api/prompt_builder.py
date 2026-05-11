from pathlib import Path
from typing import Optional

from ..config import Settings


class PromptBuilder:
    def __init__(self, system_prompt_path: Optional[Path] = None):
        self.system_prompt = self._load_system_prompt(system_prompt_path)

    def _load_system_prompt(self, system_prompt_path: Optional[Path]) -> str:
        if system_prompt_path is None:
            return self._default_korean_prompt()
        try:
            return Path(system_prompt_path).read_text(encoding="utf-8")
        except FileNotFoundError:
            return self._default_korean_prompt()

    def build_prompt(
        self,
        screenshot_shape: Optional[tuple[int, int, int]],
        previous_summary: Optional[str],
        ocr_text: Optional[str],
        settings: Settings,
    ) -> tuple[str, str]:
        system_prompt = self.system_prompt
        if settings.comment_language == "ja":
            system_prompt = system_prompt.replace("Korean", "Japanese").replace("ko", "ja")

        screenshot_info = (
            f"Screenshot dimensions: {screenshot_shape[1]}x{screenshot_shape[0]} (width x height)."
            if screenshot_shape
            else "Screenshot dimensions: unknown."
        )

        user_prompt = [
            "You will receive a game screenshot, optional OCR text, and an optional previous context summary.",
            screenshot_info,
            f"Comment language: {'Korean' if settings.comment_language == 'ko' else 'Japanese'}.",
            "Output raw JSON only. No markdown, no markdown fences, no additional explanation.",
            f"Previous summary: {previous_summary.strip()}" if previous_summary else "Previous summary: none.",
            f"OCR text: {ocr_text.strip()}" if ocr_text else "OCR text: none.",
            "Return exactly this JSON structure:",
            '{"comments":["comment1",...],"long_comments":["long1","long2"],"summary":"Brief one-sentence summary."}',
            "The screenshot is available to help you understand the scene, but if the image is not clear, use generic viewer reactions.",
            "Generate the number of comments requested by the current settings.",
        ]

        return system_prompt, "\n".join(user_prompt)

    @staticmethod
    def _default_korean_prompt() -> str:
        return (
            "You are the backend engine for a Nico-Nico / Twitch-style Danmaku comment overlay.\n"
            "You will receive a game screenshot, optional OCR text, and an optional previous context summary.\n"
            "Your task is to generate 10 short Korean live comments, 2 slightly longer Korean comments, and a 1-sentence Korean summary.\n"
            "\n"
            "Rules:\n"
            "- Comments should feel like real viewers reacting together in real time.\n"
            "- Use mostly casual Korean.\n"
            "- Mix different viewer personas:\n"
            "  - emotional viewer\n"
            "  - gamer/otaku viewer\n"
            "  - gentle roasting / tsukkomi viewer\n"
            "  - simple reactor\n"
            "  - detail observer\n"
            "- Short comments must be 1 to 6 words.\n"
            "- Do not end short comments with periods.\n"
            "- Avoid repeating the same emotion or same phrase too much.\n"
            "- Adapt to the genre and visible situation.\n"
            "- If the image is unclear, generate generic but natural reactions.\n"
            "- Output raw JSON only. Do not use markdown.\n"
        )
