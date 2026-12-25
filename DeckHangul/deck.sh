#!/usr/bin/env bash
set -eu
cd -- "$(dirname -- "$0")"
if [[ "${XDG_SESSION_TYPE:-}" != x11 || -n "${GAMESCOPE_WAYLAND_DISPLAY:-}" ]]; then
  echo "SteamOS Desktop Mode (X11) required. Wayland and Gaming Mode are unsupported."
  exit 1
fi
if [[ ! -f .venv/deck-ready ]]; then
  if [[ ! -x ./uv ]]; then
    curl -fL --retry 3 https://github.com/astral-sh/uv/releases/download/0.8.22/uv-x86_64-unknown-linux-gnu.tar.gz -o uv.tar.gz
    tar xzf uv.tar.gz --strip-components=1 uv-x86_64-unknown-linux-gnu/uv
  fi
  ./uv venv --python 3.12 --allow-existing .venv
  ./uv pip install --python .venv/bin/python -r requirements.txt
  .venv/bin/python setup_model.py
  touch .venv/deck-ready
fi
export QT_QPA_PLATFORM=xcb
exec .venv/bin/python app.py
