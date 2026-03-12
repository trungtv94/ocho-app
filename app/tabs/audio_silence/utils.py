"""Utility functions for Audio Silence Pad/Trim tab."""

import os
import platform
import shutil
from pathlib import Path

AUDIO_EXTENSIONS = {".mp3", ".wav", ".flac", ".ogg", ".m4a", ".aac", ".wma"}


def find_ffmpeg() -> str | None:
    """Locate ffmpeg binary. Resolution order:

    1. System PATH (works on macOS/Linux with brew/apt, Windows with choco/scoop)
    2. Bundled bin/ directory next to app root (for portable Windows deployment)
    Returns the full path or None.
    """
    # 1. System PATH
    system_ffmpeg = shutil.which("ffmpeg")
    if system_ffmpeg:
        return system_ffmpeg

    # 2. Bundled in bin/ relative to project root
    app_root = Path(__file__).resolve().parents[3]  # OchoApp/
    if platform.system() == "Windows":
        bundled = app_root / "bin" / "ffmpeg.exe"
    else:
        bundled = app_root / "bin" / "ffmpeg"

    if bundled.exists():
        return str(bundled)

    return None


def get_audio_files(folder: str) -> list[dict]:
    """Scan folder for audio files (non-recursive).

    Returns list of dicts: {path, filename, size_bytes}
    """
    results = []
    try:
        for entry in sorted(os.scandir(folder), key=lambda e: e.name.lower()):
            if not entry.is_file():
                continue
            ext = os.path.splitext(entry.name)[1].lower()
            if ext in AUDIO_EXTENSIONS:
                results.append({
                    "path": entry.path,
                    "filename": entry.name,
                    "size_bytes": entry.stat().st_size,
                })
    except PermissionError:
        pass
    return results


def format_filesize(size_bytes: int | float | None) -> str:
    """Convert bytes to human-readable string."""
    if not size_bytes:
        return "—"
    size_bytes = float(size_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if abs(size_bytes) < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"


def format_duration_ms(ms: float | None) -> str:
    """Convert milliseconds to M:SS.s format."""
    if ms is None:
        return "—"
    total_sec = ms / 1000
    m = int(total_sec) // 60
    s = total_sec - m * 60
    return f"{m}:{s:05.2f}"
