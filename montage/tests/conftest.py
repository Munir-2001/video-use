"""montage/tests: put montage/tools on sys.path and load tools/render.py under
a unique module name (helpers/render.py is also called render)."""

from __future__ import annotations

import importlib.util
import json
import shutil
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent.parent / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

HAS_FFMPEG = Path("/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg").exists() or shutil.which("ffmpeg") is not None
needs_ffmpeg = pytest.mark.skipif(not HAS_FFMPEG, reason="ffmpeg not installed")


def load_render():
    if "montage_render" in sys.modules:
        return sys.modules["montage_render"]
    spec = importlib.util.spec_from_file_location("montage_render", TOOLS / "render.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["montage_render"] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def mrender():
    return load_render()


def write(path: Path, data) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data))
    return path
