"""Regression tests for app startup.

v2.9.1/v2.9.2 shipped an exe that crashed instantly on launch with
``NameError: name 'version' is not defined`` in ``MainWindow.setup_ui``.
These tests construct the real MainWindow so that class of bug can never
ship silently again.
"""
import os
import sys
import unittest
from unittest.mock import MagicMock, patch

# Qt must render without a display in headless test runs
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

try:
    from PySide6.QtCore import QThread, Signal
    from PySide6.QtWidgets import QApplication
    HAS_QT = True
except Exception:
    HAS_QT = False

if HAS_QT:
    import ui.main_window as mw

    class DummyUpdateChecker(QThread):
        """Stands in for the network update check."""
        update_found = Signal(str, str, str)

        def __init__(self, version, parent=None):
            super().__init__(parent)

        def run(self):
            pass


@unittest.skipUnless(HAS_QT, "PySide6 not available")
class TestMainWindowStartup(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_window_constructs_and_uses_running_version(self):
        with patch.object(mw, "UpdateChecker", DummyUpdateChecker):
            window = mw.MainWindow(MagicMock(), "9.9.9")
        try:
            # The window must build fully and show the real running version
            self.assertEqual(window.version, "9.9.9")
            self.assertEqual(window.page_settings._app_version, "9.9.9")
            self.assertIn("v9.9.9", window.page_settings.lbl_current_version.text())

            # Settings > Updates section is wired up
            window.page_settings.set_update_available(
                "9.9.10", "https://example.com/x.exe", "x.exe")
            self.assertIn("New version available", window.page_settings.lbl_update_status.text())
        finally:
            window._skip_close_prompt = True
            window.deleteLater()
            self.app.processEvents()

    def test_force_quit_can_skip_download_prompt(self):
        with patch.object(mw, "UpdateChecker", DummyUpdateChecker):
            window = mw.MainWindow(MagicMock(), "9.9.9")
        window._skip_close_prompt = False
        window.force_quit(skip_prompt=True)
        self.assertTrue(window._skip_close_prompt)

    def test_updater_script_waits_for_process_and_swaps_atomically(self):
        from utils import update_installer as ui
        script = ui._UPDATER_SCRIPT
        # Waits for the real PID instead of a fixed sleep
        self.assertIn("Get-Process -Id $AppPid", script)
        # Atomic rename + move with retries, restoring the original on failure
        self.assertIn("Rename-Item", script)
        self.assertIn("Move-Item", script)
        self.assertIn("Update failed - keeping staged file for a retry", script)


if __name__ == "__main__":
    unittest.main()
