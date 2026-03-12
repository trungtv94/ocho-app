"""QThread workers for YouTube info extraction and download."""

from PyQt6.QtCore import QThread, pyqtSignal
from yt_dlp import YoutubeDL


class InfoWorker(QThread):
    """Extract video info without downloading."""

    info_ready = pyqtSignal(dict)    # Emits full info dict
    error = pyqtSignal(str)          # Emits error message

    def __init__(self, url: str, parent=None):
        super().__init__(parent)
        self._url = url

    def run(self):
        try:
            ydl_opts = {
                "quiet": True,
                "no_warnings": True,
                "no_color": True,
            }
            with YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(self._url, download=False)
            self.info_ready.emit(info)
        except Exception as e:
            self.error.emit(str(e))


class DownloadWorker(QThread):
    """Download a video with a specific format."""

    progress = pyqtSignal(dict)      # Emits progress hook data
    finished_ok = pyqtSignal(str)    # Emits output filepath
    error = pyqtSignal(str)          # Emits error message

    def __init__(self, url: str, format_id: str, output_dir: str, parent=None):
        super().__init__(parent)
        self._url = url
        self._format_id = format_id
        self._output_dir = output_dir

    def _progress_hook(self, d: dict):
        self.progress.emit(d)

    def run(self):
        try:
            ydl_opts = {
                "format": self._format_id + "+bestaudio/best",
                "merge_output_format": "mp4",
                "outtmpl": f"{self._output_dir}/%(title)s.%(ext)s",
                "progress_hooks": [self._progress_hook],
                "quiet": True,
                "no_warnings": True,
                "no_color": True,
            }
            with YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(self._url, download=True)
                filename = ydl.prepare_filename(info)
            self.finished_ok.emit(filename)
        except Exception as e:
            self.error.emit(str(e))
