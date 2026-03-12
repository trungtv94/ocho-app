"""QThread workers for audio scanning and silence processing."""

from PyQt6.QtCore import QThread, pyqtSignal
from pydub import AudioSegment, silence

from app.tabs.audio_silence.utils import get_audio_files


class ScanWorker(QThread):
    """Scan a folder for audio files and get their durations."""

    scan_ready = pyqtSignal(list)   # list of dicts with duration_ms added
    error = pyqtSignal(str)

    def __init__(self, folder: str, parent=None):
        super().__init__(parent)
        self._folder = folder

    def run(self):
        try:
            files = get_audio_files(self._folder)
            for f in files:
                try:
                    audio = AudioSegment.from_file(f["path"])
                    f["duration_ms"] = len(audio)
                except Exception:
                    f["duration_ms"] = None
            self.scan_ready.emit(files)
        except Exception as e:
            self.error.emit(str(e))


class ProcessWorker(QThread):
    """Batch process audio files: trim or pad silence at the end."""

    progress = pyqtSignal(int, int, str)    # current, total, filename
    file_done = pyqtSignal(str, float)      # filepath, new_duration_ms
    finished_all = pyqtSignal(int)           # total processed count
    error = pyqtSignal(str, str)            # filepath, error message

    def __init__(self, files: list[str], delta_ms: int, parent=None):
        super().__init__(parent)
        self._files = files       # list of file paths
        self._delta_ms = delta_ms  # negative = trim, positive = pad

    def run(self):
        total = len(self._files)
        done = 0

        for i, filepath in enumerate(self._files):
            filename = filepath.rsplit("/", 1)[-1].rsplit("\\", 1)[-1]
            self.progress.emit(i + 1, total, filename)

            try:
                audio = AudioSegment.from_file(filepath)

                if self._delta_ms < 0:
                    # Trim from end
                    trim_ms = abs(self._delta_ms)
                    if trim_ms >= len(audio):
                        self.error.emit(filepath, f"File too short to trim {trim_ms}ms")
                        continue
                    audio = audio[:len(audio) - trim_ms]
                elif self._delta_ms > 0:
                    # Pad silence at end
                    pad = AudioSegment.silent(
                        duration=self._delta_ms,
                        frame_rate=audio.frame_rate,
                    )
                    audio = audio + pad

                # Export back to same format, overwrite original
                ext = filepath.rsplit(".", 1)[-1].lower()
                format_map = {
                    "mp3": "mp3",
                    "wav": "wav",
                    "flac": "flac",
                    "ogg": "ogg",
                    "m4a": "mp4",
                    "aac": "adts",
                    "wma": "asf",
                }
                out_format = format_map.get(ext, ext)
                audio.export(filepath, format=out_format)

                self.file_done.emit(filepath, float(len(audio)))
                done += 1

            except Exception as e:
                self.error.emit(filepath, str(e))

        self.finished_all.emit(done)
