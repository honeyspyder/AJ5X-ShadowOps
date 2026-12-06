# Contributing

Thanks for your interest in improving ShadowOps Console.

## Development setup

```bash
git clone https://github.com/YOUR_USERNAME/ShadowOps.git
cd ShadowOps
python -m venv .venv
source .venv/bin/activate   # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
python main.py
```

## Guidelines

- Keep UI modules under `ui/pages/` and shared logic under `core/`.
- Heavy work (scans, network calls) must run in background threads.
- Match the existing dark cyber theme helpers in `core/theme.py`.
- Avoid committing `data/*.json` runtime files or virtualenvs.

## Pull requests

1. Describe what changed and why.
2. Note OS tested (Windows / Linux).
3. Keep the app version at **1.0** unless the maintainer asks otherwise.
