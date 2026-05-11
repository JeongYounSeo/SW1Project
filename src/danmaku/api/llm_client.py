import base64
import json
import time
from pathlib import Path
from typing import Optional

import cv2
import numpy as np
import requests

from ..config import Settings
from ..models import CommentResponse
from .prompt_builder import PromptBuilder


class LLMClient:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.prompt_builder = PromptBuilder(
            Path(__file__).resolve().parent.parent.parent / "prompts" / "system_prompt.txt"
        )

    def generate_comments(
        self,
        screenshot: np.ndarray,
        previous_summary: Optional[str],
        ocr_text: Optional[str],
        settings: Settings,
    ) -> CommentResponse:
        screenshot_shape = tuple(screenshot.shape) if screenshot is not None else None
        system_prompt, user_prompt = self.prompt_builder.build_prompt(
            screenshot_shape,
            previous_summary,
            ocr_text,
            settings,
        )
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        if not settings.api_key:
            print("API_KEY missing, using dummy comments")
            return self._dummy_response(settings)

        response_text = self._request_llm(messages)
        return self._parse_response(response_text)

    def _request_llm(self, messages):
        endpoint = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.settings.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.settings.api_model_name,
            "messages": messages,
            "temperature": 0.8,
            "max_tokens": 500,
            "top_p": 1,
        }
        response = requests.post(endpoint, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        data = response.json()
        choice = data.get("choices", [{}])[0]
        text = choice.get("message", {}).get("content", "")
        if not text:
            raise ValueError("LLM did not return content")
        return text

    def _parse_response(self, response_text: str, retry: int = 1) -> CommentResponse:
        try:
            payload = json.loads(response_text)
            return CommentResponse.from_dict(payload)
        except json.JSONDecodeError:
            if retry <= 0:
                raise RuntimeError("Unable to parse LLM response as JSON after retrying")
            repaired = self._repair_json(response_text)
            return self._parse_response(repaired, retry=retry - 1)
        except Exception as exc:
            raise RuntimeError(f"Unable to parse LLM response: {exc}") from exc

    def _repair_json(self, text: str) -> str:
        repair_prompt = (
            "The previous output failed to return strict JSON. "
            "Please reply with raw JSON only, using the following structure: "
            "{\"comments\":[...],\"long_comments\":[...],\"summary\":\"...\"}."
        )
        messages = [
            {"role": "system", "content": self.prompt_builder.system_prompt},
            {"role": "user", "content": repair_prompt + "\n\nPrevious output:\n" + text},
        ]
        return self._request_llm(messages)

    def _dummy_response(self, settings: Settings) -> CommentResponse:
        base_short = [
            "대박", "여기다", "와우", "지렸다", "헐", "꿀잼", "이거 실화?", "좋아", "어이쿠", "속도 미쳤다"
        ]
        long_comments = [
            "이 장면 진짜 소름 돋는다.",
            "다음에 뭐 나올지 너무 기대돼."
        ]
        summary = "게임 화면이 변했고 새로운 상황이 이어지고 있다."
        return CommentResponse(
            comments=base_short[: settings.short_comment_count],
            long_comments=long_comments[: settings.long_comment_count],
            summary=summary,
        )

    @staticmethod
    def screenshot_to_base64(screenshot: np.ndarray) -> str:
        success, buffer = cv2.imencode('.jpg', screenshot)
        if not success:
            return ""
        return base64.b64encode(buffer.tobytes()).decode('utf-8')
