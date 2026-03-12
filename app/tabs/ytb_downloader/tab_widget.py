"""YouTube Downloader tab — main UI widget."""

import os

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.constants import DEFAULT_DOWNLOAD_DIR
from app.tabs.ytb_downloader.utils import (
    build_format_label,
    filter_and_sort_formats,
    format_duration,
    format_filesize,
)
from app.tabs.ytb_downloader.worker import DownloadWorker, InfoWorker


class YTBDownloaderTab(QWidget):
    """YouTube Downloader tab UI and logic."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._info_worker: InfoWorker | None = None
        self._dl_worker: DownloadWorker | None = None
        self._formats: list[dict] = []
        self._video_url: str = ""
        self._download_dir = DEFAULT_DOWNLOAD_DIR

        self._build_ui()

    # ── UI Construction ──────────────────────────────────────────

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # Header
        header = QLabel("⬇  YouTube Video Downloader")
        header.setProperty("cssClass", "title")
        layout.addWidget(header)

        subtitle = QLabel("Paste a YouTube URL, check available formats, then download.")
        subtitle.setProperty("cssClass", "info")
        layout.addWidget(subtitle)

        # ── URL Input Row ──
        url_row = QHBoxLayout()
        url_row.setSpacing(8)

        self._url_input = QLineEdit()
        self._url_input.setPlaceholderText("https://www.youtube.com/watch?v=...")
        self._url_input.returnPressed.connect(self._on_check)
        url_row.addWidget(self._url_input, stretch=1)

        self._btn_check = QPushButton("🔍  Check")
        self._btn_check.setToolTip("Fetch video info & available formats")
        self._btn_check.clicked.connect(self._on_check)
        url_row.addWidget(self._btn_check)

        layout.addLayout(url_row)

        # ── Status Label ──
        self._status_label = QLabel("")
        self._status_label.setProperty("cssClass", "info")
        layout.addWidget(self._status_label)

        # ── Video Info Group ──
        info_group = QGroupBox("Video Info")
        info_layout = QVBoxLayout(info_group)
        info_layout.setSpacing(6)

        self._lbl_title = QLabel("Title: —")
        self._lbl_title.setWordWrap(True)
        info_layout.addWidget(self._lbl_title)

        details_row = QHBoxLayout()
        self._lbl_duration = QLabel("Duration: —")
        self._lbl_channel = QLabel("Channel: —")
        details_row.addWidget(self._lbl_duration)
        details_row.addWidget(self._lbl_channel)
        details_row.addStretch()
        info_layout.addLayout(details_row)

        layout.addWidget(info_group)

        # ── Format Selection Group ──
        fmt_group = QGroupBox("Format Selection")
        fmt_layout = QVBoxLayout(fmt_group)
        fmt_layout.setSpacing(10)

        fmt_hint = QLabel("ext │ resolution │ fps │ size │ note")
        fmt_hint.setProperty("cssClass", "info")
        fmt_layout.addWidget(fmt_hint)

        self._combo_format = QComboBox()
        self._combo_format.setMinimumHeight(36)
        self._combo_format.setEnabled(False)
        fmt_layout.addWidget(self._combo_format)

        layout.addWidget(fmt_group)

        # ── Download Row ──
        dl_row = QHBoxLayout()
        dl_row.setSpacing(8)

        self._btn_browse = QPushButton("📁  Folder")
        self._btn_browse.setProperty("cssClass", "secondary")
        self._btn_browse.setToolTip(f"Current: {self._download_dir}")
        self._btn_browse.clicked.connect(self._on_browse)
        dl_row.addWidget(self._btn_browse)

        self._btn_download = QPushButton("⬇  Download")
        self._btn_download.setProperty("cssClass", "success")
        self._btn_download.setEnabled(False)
        self._btn_download.clicked.connect(self._on_download)
        dl_row.addWidget(self._btn_download)

        layout.addLayout(dl_row)

        # ── Progress Bar ──
        self._progress_bar = QProgressBar()
        self._progress_bar.setRange(0, 100)
        self._progress_bar.setValue(0)
        self._progress_bar.setVisible(False)
        layout.addWidget(self._progress_bar)

        # ── Download Status ──
        self._dl_status_label = QLabel("")
        self._dl_status_label.setProperty("cssClass", "info")
        layout.addWidget(self._dl_status_label)

        layout.addStretch()

    # ── Slots ────────────────────────────────────────────────────

    def _on_check(self):
        url = self._url_input.text().strip()
        if not url:
            self._set_status("⚠️  Please enter a YouTube URL.", is_error=True)
            return

        self._video_url = url
        self._set_status("⏳  Fetching video info...")
        self._btn_check.setEnabled(False)
        self._btn_download.setEnabled(False)
        self._combo_format.clear()
        self._combo_format.setEnabled(False)
        self._formats = []

        self._info_worker = InfoWorker(url, parent=self)
        self._info_worker.info_ready.connect(self._on_info_ready)
        self._info_worker.error.connect(self._on_info_error)
        self._info_worker.finished.connect(self._on_info_finished)
        self._info_worker.start()

    def _on_info_ready(self, info: dict):
        title = info.get("title", "Unknown")
        duration = info.get("duration")
        channel = info.get("channel", info.get("uploader", "Unknown"))

        self._lbl_title.setText(f"Title: {title}")
        self._lbl_duration.setText(f"Duration: {format_duration(duration)}")
        self._lbl_channel.setText(f"Channel: {channel}")

        raw_formats = info.get("formats", [])
        self._formats = filter_and_sort_formats(raw_formats)

        if not self._formats:
            self._set_status("⚠️  No downloadable formats found.", is_error=True)
            return

        self._combo_format.clear()
        for fmt in self._formats:
            label = build_format_label(fmt)
            self._combo_format.addItem(label, fmt.get("format_id"))
        self._combo_format.setEnabled(True)
        self._btn_download.setEnabled(True)

        self._set_status(f"✅  Found {len(self._formats)} formats. Select one and download.")

    def _on_info_error(self, msg: str):
        self._set_status(f"❌  Error: {msg}", is_error=True)

    def _on_info_finished(self):
        self._btn_check.setEnabled(True)
        self._info_worker = None

    def _on_browse(self):
        folder = QFileDialog.getExistingDirectory(
            self, "Select Download Folder", self._download_dir
        )
        if folder:
            self._download_dir = folder
            self._btn_browse.setToolTip(f"Current: {folder}")
            self._dl_status_label.setText(f"📂  Download folder: {folder}")

    def _on_download(self):
        idx = self._combo_format.currentIndex()
        if idx < 0:
            self._set_status("⚠️  Please select a format.", is_error=True)
            return

        format_id = self._combo_format.currentData()
        if not format_id:
            return

        self._btn_download.setEnabled(False)
        self._btn_check.setEnabled(False)
        self._progress_bar.setVisible(True)
        self._progress_bar.setValue(0)
        self._dl_status_label.setText("⏳  Starting download...")

        self._dl_worker = DownloadWorker(
            url=self._video_url,
            format_id=str(format_id),
            output_dir=self._download_dir,
            parent=self,
        )
        self._dl_worker.progress.connect(self._on_dl_progress)
        self._dl_worker.finished_ok.connect(self._on_dl_finished)
        self._dl_worker.error.connect(self._on_dl_error)
        self._dl_worker.finished.connect(self._on_dl_thread_done)
        self._dl_worker.start()

    def _on_dl_progress(self, d: dict):
        status = d.get("status", "")
        if status == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            downloaded = d.get("downloaded_bytes", 0)
            if total > 0:
                pct = int(downloaded / total * 100)
                self._progress_bar.setValue(pct)
                self._dl_status_label.setText(
                    f"⬇  Downloading: {format_filesize(downloaded)} / {format_filesize(total)} ({pct}%)"
                )
            else:
                self._dl_status_label.setText(
                    f"⬇  Downloading: {format_filesize(downloaded)}"
                )
        elif status == "finished":
            self._progress_bar.setValue(100)
            self._dl_status_label.setText("🔄  Merging streams...")

    def _on_dl_finished(self, filepath: str):
        self._dl_status_label.setText(f"✅  Saved to: {filepath}")
        self._dl_status_label.setProperty("cssClass", "success")
        self._dl_status_label.style().unpolish(self._dl_status_label)
        self._dl_status_label.style().polish(self._dl_status_label)

    def _on_dl_error(self, msg: str):
        self._dl_status_label.setText(f"❌  Download failed: {msg}")
        self._dl_status_label.setProperty("cssClass", "error")
        self._dl_status_label.style().unpolish(self._dl_status_label)
        self._dl_status_label.style().polish(self._dl_status_label)

    def _on_dl_thread_done(self):
        self._btn_download.setEnabled(True)
        self._btn_check.setEnabled(True)
        self._dl_worker = None

    # ── Helpers ──────────────────────────────────────────────────

    def _set_status(self, text: str, is_error: bool = False):
        self._status_label.setText(text)
        css_class = "error" if is_error else "info"
        self._status_label.setProperty("cssClass", css_class)
        self._status_label.style().unpolish(self._status_label)
        self._status_label.style().polish(self._status_label)
