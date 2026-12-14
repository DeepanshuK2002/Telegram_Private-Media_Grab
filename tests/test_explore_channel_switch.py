"""Regression tests for switching channels in the Explore view.

Opening a second channel used to do nothing: the channel list re-renders
(refresh, pin toggle, search close) destroy the QListWidgetItems, and the
click handler then called setBackground() on the deleted "active item",
raised RuntimeError and aborted before updating the right panel - leaving
it stuck on the previously opened channel.
"""
import os
import sys
import unittest
from unittest.mock import MagicMock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

try:
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QApplication
    HAS_QT = True
except Exception:
    HAS_QT = False

if HAS_QT:
    from ui.views.explore_view import ExploreView


@unittest.skipUnless(HAS_QT, "PySide6 not available")
class TestExploreChannelSwitch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.view = ExploreView()
        self.worker = MagicMock()
        self.view.worker = self.worker
        self.view.all_channels = [
            {"id": "-1001111111111", "title": "Channel A", "username": "@a",
             "is_channel": True, "is_group": False, "pinned": 0},
            {"id": "-1002222222222", "title": "Channel B", "username": "@b",
             "is_channel": True, "is_group": False, "pinned": 0},
        ]
        self.view.filter_channels()

    def test_switch_after_list_refresh(self):
        self.view.on_channel_item_clicked(self.view.channel_list.item(0))
        self.assertEqual(self.view.current_channel_id, "-1001111111111")

        # A refresh destroys and recreates the list items
        self.view.filter_channels()

        self.view.on_channel_item_clicked(self.view.channel_list.item(1))
        self.assertEqual(self.view.current_channel_id, "-1002222222222",
                         "right panel stuck on the previous channel")
        self.assertEqual(self.worker.fetch_channel_media.call_count, 2)

    def test_stale_clicked_item_is_ignored(self):
        self.view.on_channel_item_clicked(self.view.channel_list.item(0))
        stale_item = self.view.channel_list.item(1)
        self.view.filter_channels()  # deletes stale_item
        self.view.on_channel_item_clicked(stale_item)  # must not raise
        self.assertEqual(self.view.current_channel_id, "-1001111111111")

    def test_active_highlight_restored_after_rerender(self):
        self.view.on_channel_item_clicked(self.view.channel_list.item(0))
        self.view.filter_channels()
        self.assertIsNotNone(self.view._active_channel_item)
        data = self.view._active_channel_item.data(Qt.UserRole)
        self.assertEqual(str(data["id"]), "-1001111111111")


if __name__ == "__main__":
    unittest.main()
