# Danmaku AI

A Windows desktop MVP for a Danmaku-style real-time comment overlay that watches a game screen, detects meaningful changes, and displays generated overlay comments.

## Overview

This Python project captures the screen or a configured region, detects screen changes with OpenCV, sends context to an LLM API, and renders scrolling overlay comments using PySide6.

## Features

- Screen capture for full display or fixed region
- Change detection with configurable threshold and cooldown
- Transparent click-through overlay window on Windows
- Placeholder OCR support and previous summary context
- JSON validation of API output with built-in dataclass validation

## Installation

1. Create a Python environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```


2. Copy `.env.example` to `.env` and fill in your API settings

```powershell
Copy-Item .env.example .env
```

## Configuration

Edit `.env` or use the settings dialog in the app.

- `API_KEY` — your OpenAI or compatible API key
- `API_MODEL_NAME` — model name, e.g. `gpt-4o-mini`
- `COMMENT_LANGUAGE` — `ko` or `ja`
- `CAPTURE_INTERVAL_SECONDS` — screenshot polling interval
- `CHANGE_THRESHOLD` — screen difference threshold
- `COOLDOWN_SECONDS` — minimum seconds between LLM calls
- `TARGET_REGION` — optional capture region `x,y,width,height`
- `DIALOGUE_REGION` — optional OCR region `x,y,width,height`

## Running

```powershell
python run.py
```

The app starts the transparent overlay and displays a settings window first. If `API_KEY` is missing, the app falls back to demo comments.

## Testing

1. Run the overlay test to verify comment rendering without API or capture logic:

```powershell
python test_overlay.py
```

2. Run the capture test to save the current screen to `test_capture.png`:

```powershell
python test_capture.py
```

3. Run the main app and watch console logs for status messages:

```powershell
python run.py
```

Console logs include `settings loaded`, `overlay started`, `capture started`, `diff score`, `changed`, `cooldown active`, and dummy comment usage if the API key is missing.

## Capture Region

To restrict capture to a region, set `TARGET_REGION` in `.env` using `x,y,width,height`.

If you want to OCR only a dialogue box, set `DIALOGUE_REGION` in the same format.

## Limitations

- OCR is a placeholder and currently returns an empty string.
- LLM integration uses OpenAI chat completions as an example.
- Image reasoning is limited in the prompt builder; a real implementation should send structured image context or use a vision-enabled API.
- Overlay performance is basic and may need optimization for very dense comment streams.

## Future improvements

- Add optional OCR with `pytesseract` / `easyocr`
- Support real screenshots description or vision APIs
- Add a full settings UI to choose regions with live preview
- Add keyboard shortcuts to toggle overlay visibility
- Add better overlap handling and lane management for comments
