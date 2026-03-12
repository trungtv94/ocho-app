"""Audio Silence Pad/Trim tab — main UI widget."""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QCheckBox,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QProgressBar,
    QPushButton,
    QSlider,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.tabs.audio_silence.utils import find_ffmpeg, format_duration_ms, format_filesize
from app.tabs.audio_silence.worker import ProcessWorker, ScanWorker


class AudioSilenceTab(QWidget):
    """Audio Silence Pad/Trim tab UI and logic."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._scan_worker: ScanWorker | None = None
        self._process_worker: ProcessWorker | None = None
        self._files: list[dict] = []  # scanned file info
        self._folder: str = ""

        self._build_ui()
        self._check_ffmpeg()

    # ── UI Construction ──────────────────────────────────────────

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(12)

        # ── Header Row: title + folder btn ──
        header_row = QHBoxLayout()
        header = QLabel("🔇  Audio Silence Pad / Trim")
        header.setProperty("cssClass", "title")
        header_row.addWidget(header)
        header_row.addStretch()

        self._btn_folder = QPushButton("📁  Choose Folder")
        self._btn_folder.clicked.connect(self._on_browse_folder)
        header_row.addWidget(self._btn_folder)
        layout.addLayout(header_row)

        # ── Info row: ffmpeg + folder path ──
        info_row = QHBoxLayout()
        self._ffmpeg_label = QLabel("")
        self._ffmpeg_label.setProperty("cssClass", "info")
        info_row.addWidget(self._ffmpeg_label)
        info_row.addStretch()
        self._lbl_folder = QLabel("No folder selected")
        self._lbl_folder.setProperty("cssClass", "info")
        info_row.addWidget(self._lbl_folder)
        layout.addLayout(info_row)

        # ── Select All + count ──
        sel_row = QHBoxLayout()
        self._chk_select_all = QCheckBox("Select All")
        self._chk_select_all.setChecked(True)
        self._chk_select_all.stateChanged.connect(self._on_select_all_toggled)
        sel_row.addWidget(self._chk_select_all)
        sel_row.addStretch()
        self._lbl_count = QLabel("0 files")
        self._lbl_count.setProperty("cssClass", "info")
        sel_row.addWidget(self._lbl_count)
        layout.addLayout(sel_row)

        # ── File Table (takes all remaining space) ──
        self._table = QTableWidget()
        self._table.setColumnCount(4)
        self._table.setHorizontalHeaderLabels(["✓", "Filename", "Duration", "Size"])
        self._table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self._table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self._table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self._table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self._table.setColumnWidth(0, 40)
        self._table.setColumnWidth(2, 100)
        self._table.setColumnWidth(3, 90)
        self._table.verticalHeader().setVisible(False)
        self._table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self._table, stretch=1)  # ← stretch=1 chiếm max space

        # ── Compact Bottom Bar: Slider + Delta + Process ──
        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(12)

        lbl_trim = QLabel("← Trim")
        lbl_trim.setProperty("cssClass", "info")
        bottom_row.addWidget(lbl_trim)

        self._slider = QSlider(Qt.Orientation.Horizontal)
        self._slider.setRange(-20, 20)
        self._slider.setValue(0)
        self._slider.setSingleStep(1)
        self._slider.setPageStep(5)
        self._slider.setTickPosition(QSlider.TickPosition.NoTicks)
        self._slider.valueChanged.connect(self._on_slider_changed)
        self._slider.setFixedWidth(260)
        bottom_row.addWidget(self._slider)

        lbl_pad = QLabel("Pad →")
        lbl_pad.setProperty("cssClass", "info")
        bottom_row.addWidget(lbl_pad)

        self._lbl_delta = QLabel("0.0s")
        self._lbl_delta.setProperty("cssClass", "subtitle")
        self._lbl_delta.setFixedWidth(50)
        self._lbl_delta.setAlignment(Qt.AlignmentFlag.AlignCenter)
        bottom_row.addWidget(self._lbl_delta)

        bottom_row.addStretch()

        self._btn_process = QPushButton("⚡  Process Selected")
        self._btn_process.setProperty("cssClass", "success")
        self._btn_process.setEnabled(False)
        self._btn_process.clicked.connect(self._on_process)
        bottom_row.addWidget(self._btn_process)

        layout.addLayout(bottom_row)

        # ── Progress + Status ──
        self._progress_bar = QProgressBar()
        self._progress_bar.setRange(0, 100)
        self._progress_bar.setValue(0)
        self._progress_bar.setVisible(False)
        layout.addWidget(self._progress_bar)

        self._status_label = QLabel("")
        self._status_label.setProperty("cssClass", "info")
        layout.addWidget(self._status_label)

    # ── ffmpeg check ─────────────────────────────────────────────

    def _check_ffmpeg(self):
        ffmpeg_path = find_ffmpeg()
        if ffmpeg_path:
            self._ffmpeg_label.setText(f"✅  ffmpeg: {ffmpeg_path}")
        else:
            self._ffmpeg_label.setText("⚠️  ffmpeg not found! Install ffmpeg or place ffmpeg binary in bin/ folder.")
            self._ffmpeg_label.setProperty("cssClass", "error")
            self._ffmpeg_label.style().unpolish(self._ffmpeg_label)
            self._ffmpeg_label.style().polish(self._ffmpeg_label)

    # ── Slots ────────────────────────────────────────────────────

    def _on_browse_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Audio Folder")
        if not folder:
            return

        self._folder = folder
        self._lbl_folder.setText(folder)
        self._set_status("⏳  Scanning folder...")
        self._btn_folder.setEnabled(False)
        self._table.setRowCount(0)
        self._files = []

        self._scan_worker = ScanWorker(folder, parent=self)
        self._scan_worker.scan_ready.connect(self._on_scan_ready)
        self._scan_worker.error.connect(self._on_scan_error)
        self._scan_worker.finished.connect(self._on_scan_finished)
        self._scan_worker.start()

    def _on_scan_ready(self, files: list[dict]):
        self._files = files
        self._table.setRowCount(len(files))

        for row, f in enumerate(files):
            # Checkbox
            chk = QTableWidgetItem()
            chk.setCheckState(Qt.CheckState.Checked)
            chk.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self._table.setItem(row, 0, chk)

            # Filename
            name_item = QTableWidgetItem(f["filename"])
            self._table.setItem(row, 1, name_item)

            # Duration
            dur_str = format_duration_ms(f.get("duration_ms"))
            dur_item = QTableWidgetItem(dur_str)
            dur_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self._table.setItem(row, 2, dur_item)

            # Size
            size_item = QTableWidgetItem(format_filesize(f["size_bytes"]))
            size_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self._table.setItem(row, 3, size_item)

        self._lbl_count.setText(f"{len(files)} files")
        self._btn_process.setEnabled(len(files) > 0)
        self._set_status(f"✅  Found {len(files)} audio files.")

    def _on_scan_error(self, msg: str):
        self._set_status(f"❌  Scan error: {msg}", is_error=True)

    def _on_scan_finished(self):
        self._btn_folder.setEnabled(True)
        self._scan_worker = None

    def _on_slider_changed(self, value: int):
        delta = value / 10.0
        sign = "+" if delta > 0 else ""
        self._lbl_delta.setText(f"{sign}{delta:.1f}s")

    def _on_select_all_toggled(self, state: int):
        check = Qt.CheckState.Checked if state == 2 else Qt.CheckState.Unchecked
        for row in range(self._table.rowCount()):
            item = self._table.item(row, 0)
            if item:
                item.setCheckState(check)

    def _on_process(self):
        # Gather selected files
        selected_paths = []
        for row in range(self._table.rowCount()):
            item = self._table.item(row, 0)
            if item and item.checkState() == Qt.CheckState.Checked:
                selected_paths.append(self._files[row]["path"])

        if not selected_paths:
            self._set_status("⚠️  No files selected.", is_error=True)
            return

        delta_val = self._slider.value()
        if delta_val == 0:
            self._set_status("⚠️  Slider is at 0 — nothing to do.", is_error=True)
            return

        delta_ms = int(delta_val * 100)  # slider value * 100 = ms (e.g. 5 → 500ms)

        self._btn_process.setEnabled(False)
        self._btn_folder.setEnabled(False)
        self._progress_bar.setVisible(True)
        self._progress_bar.setRange(0, len(selected_paths))
        self._progress_bar.setValue(0)

        action = "Trimming" if delta_ms < 0 else "Padding"
        self._set_status(f"⏳  {action} {len(selected_paths)} files...")

        self._process_worker = ProcessWorker(selected_paths, delta_ms, parent=self)
        self._process_worker.progress.connect(self._on_proc_progress)
        self._process_worker.file_done.connect(self._on_proc_file_done)
        self._process_worker.error.connect(self._on_proc_error)
        self._process_worker.finished_all.connect(self._on_proc_finished)
        self._process_worker.finished.connect(self._on_proc_thread_done)
        self._process_worker.start()

    def _on_proc_progress(self, current: int, total: int, filename: str):
        self._progress_bar.setValue(current)
        self._set_status(f"⏳  [{current}/{total}] Processing: {filename}")

    def _on_proc_file_done(self, filepath: str, new_duration_ms: float):
        # Update table duration for this file
        for row, f in enumerate(self._files):
            if f["path"] == filepath:
                dur_item = self._table.item(row, 2)
                if dur_item:
                    dur_item.setText(format_duration_ms(new_duration_ms))
                f["duration_ms"] = new_duration_ms
                break

    def _on_proc_error(self, filepath: str, msg: str):
        filename = filepath.rsplit("/", 1)[-1].rsplit("\\", 1)[-1]
        self._set_status(f"❌  {filename}: {msg}", is_error=True)

    def _on_proc_finished(self, count: int):
        self._set_status(f"✅  Done! Processed {count} files.", is_error=False)
        self._status_label.setProperty("cssClass", "success")
        self._status_label.style().unpolish(self._status_label)
        self._status_label.style().polish(self._status_label)

    def _on_proc_thread_done(self):
        self._btn_process.setEnabled(True)
        self._btn_folder.setEnabled(True)
        self._process_worker = None

    # ── Helpers ──────────────────────────────────────────────────

    def _set_status(self, text: str, is_error: bool = False):
        self._status_label.setText(text)
        css_class = "error" if is_error else "info"
        self._status_label.setProperty("cssClass", css_class)
        self._status_label.style().unpolish(self._status_label)
        self._status_label.style().polish(self._status_label)
