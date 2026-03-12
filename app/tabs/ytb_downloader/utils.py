"""Utility functions for YouTube Downloader tab."""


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


def format_duration(seconds: int | float | None) -> str:
    """Convert seconds to HH:MM:SS or MM:SS."""
    if not seconds:
        return "—"
    seconds = int(seconds)
    h, remainder = divmod(seconds, 3600)
    m, s = divmod(remainder, 60)
    if h > 0:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"


def build_format_label(fmt: dict) -> str:
    """Build a human-readable label for a format entry.

    Example: "mp4 │ 1920x1080 │ 30fps │ 45.2 MB │ premium"
    """
    ext = fmt.get("ext", "?")

    width = fmt.get("width")
    height = fmt.get("height")
    resolution = fmt.get("resolution")
    if not resolution or resolution == "audio only":
        if width and height:
            resolution = f"{width}x{height}"
        elif height:
            resolution = f"{height}p"
        else:
            resolution = "audio only"

    fps = fmt.get("fps")
    fps_str = f"{int(fps)}fps" if fps else "—"

    filesize = fmt.get("filesize") or fmt.get("filesize_approx")
    size_str = format_filesize(filesize)

    note = fmt.get("format_note", "")

    return f"{ext} │ {resolution} │ {fps_str} │ {size_str} │ {note}"


def filter_and_sort_formats(formats: list[dict]) -> list[dict]:
    """Filter out storyboard/mhtml and sort by resolution DESC, then fps DESC.

    Returns list of dicts with video formats first, then audio-only.
    """
    video_formats = []
    audio_formats = []

    for fmt in formats:
        ext = fmt.get("ext", "")
        vcodec = fmt.get("vcodec", "none")
        protocol = fmt.get("protocol", "")

        # Skip storyboard, mhtml, m3u8 fragments
        if ext in ("mhtml", "storyboard"):
            continue
        if "storyboard" in fmt.get("format_note", "").lower():
            continue
        if protocol in ("m3u8_native",):
            continue

        height = fmt.get("height") or 0
        fps = fmt.get("fps") or 0

        if vcodec and vcodec != "none":
            video_formats.append(fmt)
        else:
            audio_formats.append(fmt)

    # Sort video: resolution DESC, fps DESC
    video_formats.sort(key=lambda f: (f.get("height") or 0, f.get("fps") or 0), reverse=True)
    # Sort audio: bitrate DESC
    audio_formats.sort(key=lambda f: (f.get("tbr") or 0), reverse=True)

    return video_formats + audio_formats
