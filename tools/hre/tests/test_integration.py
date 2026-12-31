import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


class Integration(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="HRE 测试 ")
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.data = self.root / "资料库 空格"

    def invoke(self, *args, status=0):
        p = subprocess.run([sys.executable, "-m", "hre", "--data-dir", str(self.data), *args],
                           cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=10)
        self.assertEqual(p.returncode, status, p.stdout + p.stderr)
        return json.loads(p.stdout) if p.stdout else None

    def test_resume_idempotence_and_report(self):
        self.invoke("init")
        self.assertEqual(self.invoke("discover")["new_seed_tasks"], 1)
        self.assertEqual(self.invoke("run", "--limit", "1")["completed"], 1)
        self.assertEqual(self.invoke("status")["pending"], 2)
        self.assertEqual(self.invoke("run")["completed"], 2)
        self.assertEqual(self.invoke("run")["attempted"], 0)
        self.assertEqual(self.invoke("status")["page_versions"], 3)
        self.assertEqual(len(self.invoke("search", "ED80")), 2)
        self.assertEqual(self.invoke("verify")["referenced_blobs"], 3)
        self.invoke("report")
        out = self.data / "reports" / "telescope_demo"
        self.assertIn("不是史料", (out / "REPORT.md").read_text(encoding="utf8"))
        links = [json.loads(line) for line in (out / "LINKS.jsonl").read_text(encoding="utf8").splitlines()]
        self.assertTrue(any(row["fragment"] == "post1" for row in links))
        self.assertTrue(any(row["kind"] == "external" for row in links))
        self.assertTrue(any("utm_source" in row["href_raw"] for row in links))
        self.assertEqual(len(list((self.data / "blobs").glob("*/*"))), 3)

    def test_import_dry_run_then_save_again(self):
        z = self.root / "研究原包.zip"
        with ZipFile(z, "w") as writer:
            writer.writestr("a.txt", "相同")
            writer.writestr("b.txt", "相同")
        original = z.read_bytes()
        preview = self.invoke("import", "--dry-run", "--path", str(z))
        self.assertEqual((preview["occurrences"], preview["unique_blobs"]), (2, 1))
        self.assertFalse(self.data.exists())
        one = self.invoke("import", "--path", str(z))
        two = self.invoke("import", "--path", str(z))
        self.assertEqual(one["manifest"], two["manifest"])
        self.assertEqual(z.read_bytes(), original)
        self.assertEqual(self.invoke("verify")["referenced_blobs"], 1)
        entry = next((self.data / "blobs").glob("*/*"))
        entry.write_bytes(b"corruption")
        self.assertEqual(len(self.invoke("verify", status=2)["missing_or_corrupt"]), 1)

    def test_reject_nonfixture_hostname(self):
        config = self.root / "pol.json"
        url = "https://example.org/"
        config.write_text(json.dumps({"project":"test", "mode":"offline", "pages":{url:"test.html"},
                                      "seeds":[url]}), encoding="utf-8")
        self.invoke("--config", str(config), "run", status=2)

    def test_orphaned_worker_does_not_commit(self):
        from hre.store import Store
        db = Store(self.root / "lease.sqlite3")
        self.addCleanup(db.close)
        db.enqueue("fixture", "https://a.invalid/")
        older = db.claim("fixture")
        db.db.execute("UPDATE tasks SET expires=0")
        newer = db.claim("fixture")
        page = {"title": "fixture", "text":"test", "encoding":"utf-8", "links":[]}
        self.assertFalse(db.complete_page("fixture", older, "a"*64, page, ["https://a.invalid/child"]))
        self.assertEqual(db.status("fixture")["page_versions"], 0)
        self.assertTrue(db.complete_page("fixture", newer, "a"*64, page, ["https://a.invalid/child"]))
        self.assertEqual(db.status("fixture")["pending"], 1)
