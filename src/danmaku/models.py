from dataclasses import dataclass
from typing import Any, Dict, List, Optional


@dataclass
class CommentResponse:
    comments: List[str]
    long_comments: List[str]
    summary: str

    @classmethod
    def from_dict(cls, payload: Dict[str, Any]) -> "CommentResponse":
        if not isinstance(payload, dict):
            raise ValueError("Response payload must be a dictionary")

        comments = payload.get("comments")
        long_comments = payload.get("long_comments")
        summary = payload.get("summary")

        if not isinstance(comments, list) or len(comments) != 10:
            raise ValueError("comments must be a list of 10 strings")
        if not all(isinstance(item, str) for item in comments):
            raise ValueError("each comment must be a string")

        if not isinstance(long_comments, list) or len(long_comments) != 2:
            raise ValueError("long_comments must be a list of 2 strings")
        if not all(isinstance(item, str) for item in long_comments):
            raise ValueError("each long_comment must be a string")

        if not isinstance(summary, str):
            raise ValueError("summary must be a string")

        return cls(
            comments=[item.strip() for item in comments],
            long_comments=[item.strip() for item in long_comments],
            summary=summary.strip(),
        )
