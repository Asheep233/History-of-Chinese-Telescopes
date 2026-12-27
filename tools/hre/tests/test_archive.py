import stat
from pathlib import Path
import tempfile
import unittest
import zipfile

from hre.archive import BlobStore, import_local


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.store = BlobStore(self.base / "blobs")
        self.src = self.base / "source.zip"

    def test_dry_run_dedup_and_integrity(self):
        with zipfile.ZipFile(self.src, "w") as z:
            z.writestr("a/a.txt", b"same")
            z.writestr("b.txt", b"same")
        before = self.src.read_bytes()
        rows = import_local(self.src, self.store, dry_run=True)
        self.assertFalse(self.store.root.exists())
        self.assertEqual(2, len(rows))
        self.assertEqual(1, len({r["sha"] for r in rows}))
        self.assertEqual(rows, import_local(self.src, self.store))
        self.assertEqual(rows, import_local(self.src, self.store))
        self.assertEqual(before, self.src.read_bytes())
        sha = rows[0]["sha"]
        self.assertEqual(b"same", self.store.get(sha))
        (self.store.root / sha[:2] / sha).write_bytes(b"bad")
        with self.assertRaises(ValueError):
            self.store.get(sha)

    def test_reject_unsafe_members_before_writes(self):
        for name in ("../escape", "C:/escape", "a\\escape", "/escape", "con.txt"):
            with self.subTest(name=name):
                with zipfile.ZipFile(self.src, "w") as z:
                    z.writestr("normal.txt", "valid")
                    info = zipfile.ZipInfo("placeholder")
                    info.filename = name  # preserve literal backslash on Windows
                    z.writestr(info, "invalid")
                with self.assertRaises(ValueError):
                    import_local(self.src, self.store)
                self.assertFalse(self.store.root.exists())

    def test_reject_zip_symlink_and_ratio(self):
        symlink = zipfile.ZipInfo("link")
        symlink.create_system = 3
        symlink.external_attr = (stat.S_IFLNK | 0o777) << 16
        with zipfile.ZipFile(self.src, "w") as z:
            z.writestr(symlink, "target")
        with self.assertRaises(ValueError):
            import_local(self.src, self.store)
        with zipfile.ZipFile(self.src, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("high-ratio.txt", b"z" * 100000)
        with self.assertRaises(ValueError):
            import_local(self.src, self.store)

    def test_directory_import_skips_blob_subtree(self):
        root = self.base / "source"
        root.mkdir()
        (root / "plain.txt").write_bytes(b"plain")
        store = BlobStore(root / ".blobs")
        one = import_local(root, store)
        self.assertEqual(one, import_local(root, store))
        self.assertEqual(1, len(one))


if __name__ == "__main__":
    unittest.main()
