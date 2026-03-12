"""Main application window with tab container."""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QMainWindow, QTabWidget

from app.constants import APP_NAME, APP_VERSION
from app.tabs.ytb_downloader.tab_widget import YTBDownloaderTab
from app.tabs.audio_silence.tab_widget import AudioSilenceTab


class MainWindow(QMainWindow):
    """Root window containing the tab widget."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION}")
        self.setMinimumSize(780, 600)
        self.resize(900, 680)

        # Central tab widget
        self._tabs = QTabWidget()
        self._tabs.setTabPosition(QTabWidget.TabPosition.North)
        self._tabs.setDocumentMode(True)
        self.setCentralWidget(self._tabs)

        # Register tabs
        self._register_tabs()

    def _register_tabs(self):
        """Add all feature tabs here. New tabs = one line each."""
        self._tabs.addTab(YTBDownloaderTab(), "🎬  YouTube Downloader")
        self._tabs.addTab(AudioSilenceTab(), "🔇  Audio Silence")
        # Future tabs:
        # self._tabs.addTab(SomeOtherTab(), "🔧  Tool Name")
