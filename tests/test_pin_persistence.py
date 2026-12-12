"""Regression tests for channel pin persistence.

The same channel used to be cached twice - '-100123' by the dialog list and
'123' by the media/download path. A pin was stored on one row only, so after a
refresh or restart the other row's "not pinned" state won and the pin vanished.
"""
import os
import shutil
import sqlite3
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import database


def clean(cid):
    cid = str(cid)
    return cid[4:] if cid.startswith("-100") else cid


class TestPinPersistence(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self._old_path = database.DB_PATH
        database.DB_PATH = os.path.join(self.tmp, "test.db")

    def tearDown(self):
        database.DB_PATH = self._old_path
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _dialogs(self):
        return [{"id": f"-10044001761{i:02d}", "title": f"Channel {i}", "username": f"@ch{i}",
                 "is_channel": True, "is_group": False, "unread_count": 0, "date": "Dec 13"}
                for i in range(1, 6)]

    def test_duplicate_rows_are_merged(self):
        dialogs = self._dialogs()
        database.cache_channels_list(dialogs, account_id="default")
        for cid in (dialogs[0]["id"], dialogs[1]["id"]):
            database.cache_channel(clean(cid), "Dup", "")
        rows = database.get_cached_channels_list()
        self.assertEqual(len(rows), 5)
        ids = [str(r["channel_id"]) for r in rows]
        self.assertEqual(len(ids), len(set(ids)))

    def test_pins_survive_restart_and_refresh(self):
        dialogs = self._dialogs()
        database.cache_channels_list(dialogs, account_id="default")
        # media path creates duplicates for 3 of them
        for cid in (dialogs[0]["id"], dialogs[1]["id"], dialogs[3]["id"]):
            database.cache_channel(clean(cid), "Dup", "")
        for d in dialogs[:4]:
            database.set_channel_pinned(d["id"], True)

        # "restart": read back from the DB only
        rows = database.get_cached_channels_list()
        pinned = [r for r in rows if r.get("pinned")]
        self.assertEqual(len(pinned), 4, "a pin was lost after restart")

        # dialog refresh merge must not clear pins (fresh dialogs have no flag)
        pinned_map = {}
        for ch in rows:
            cid = str(ch.get("channel_id") or "")
            full = f"-100{cid}" if cid.isdigit() else cid
            pinned_map[full] = pinned_map.get(full, False) or bool(ch.get("pinned", 0))
        refreshed = []
        for d in dialogs:
            d = dict(d)
            if d["id"] in pinned_map:
                d["pinned"] = pinned_map[d["id"]]
            refreshed.append(d)
        self.assertEqual(sum(1 for d in refreshed if d.get("pinned")), 4)

    def test_unpin_clears_every_id_format(self):
        dialogs = self._dialogs()
        database.cache_channels_list(dialogs, account_id="default")
        database.cache_channel(clean(dialogs[0]["id"]), "", "")
        database.set_channel_pinned(dialogs[0]["id"], True)
        database.set_channel_pinned(dialogs[0]["id"], False)

        conn = sqlite3.connect(database.DB_PATH)
        try:
            left = conn.execute(
                "SELECT COUNT(*) FROM channels_cache WHERE pinned=1 AND (channel_id=? OR channel_id=?)",
                (dialogs[0]["id"], clean(dialogs[0]["id"]))
            ).fetchone()[0]
        finally:
            conn.close()
        self.assertEqual(left, 0)

    def test_pinning_uncached_channel_persists(self):
        database.set_channel_pinned("-1009999999999", True)
        rows = database.get_cached_channels_list()
        self.assertTrue(any(clean(r["channel_id"]) == "9999999999" and r.get("pinned") for r in rows))


if __name__ == "__main__":
    unittest.main()
