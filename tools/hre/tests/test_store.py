import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

from hre.store import Store


class StoreTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        path = Path(temp.name) / "catalog.sqlite"
        self.a, self.b = Store(path), Store(path)
        self.addCleanup(self.a.close)
        self.addCleanup(self.b.close)

    def test_leases_reclaim_and_stale_worker(self):
        with patch("hre.store.time.time", return_value=100):
            self.assertTrue(self.a.enqueue("p", "https://example/a"))
            self.assertFalse(self.b.enqueue("p", "https://example/a"))
            first = self.a.claim("p", 10)
            self.assertIsNone(self.b.claim("p"))
        with patch("hre.store.time.time", return_value=111):
            self.assertFalse(self.a.finish(first["id"], first["token"]))
            second = self.b.claim("p")
            self.assertEqual(first["id"], second["id"])
            self.assertNotEqual(first["token"], second["token"])
            self.assertFalse(self.a.finish(first["id"], first["token"]))
            self.assertTrue(self.b.finish(second["id"], second["token"]))
            self.assertEqual(self.a.status("p")["completed"], 1)

    def test_versions_links_and_isolation(self):
        args = ("p", "https://example/a", "digest", "Title", "text", "utf-8")
        links = [{"url": "https://example/b", "kind": "page", "label": "Link"}]
        self.assertTrue(self.a.record_page(*args, links))
        self.assertFalse(self.a.record_page(*args, links))
        self.assertTrue(self.a.record_page(*args[:2], "next", *args[3:], links))
        self.assertEqual(len(self.b.pages("p")), 2)
        self.assertEqual(len(self.b.pages("other")), 0)
        self.assertEqual(self.b.db.execute("SELECT COUNT(*) FROM links").fetchone()[0], 2)
        self.assertTrue(self.b.verify()["ok"])

    def test_failed_only_retry(self):
        for url, status in (("first", "failed"), ("second", "blocked")):
            self.a.enqueue("p", url)
            job = self.a.claim("p")
            self.assertTrue(self.a.finish(job["id"], job["token"], status=status))
        self.assertEqual(self.a.retry("p"), 1)
        self.assertEqual(self.b.claim("p")["url"], "first")
        self.assertEqual(self.b.status("p")["blocked"], 1)
