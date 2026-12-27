"""Local SQLite queue and immutable page-version metadata for the offline prototype."""
from contextlib import contextmanager
from pathlib import Path
import sqlite3
import time
import uuid


class Store:
    def __init__(self, path):
        if str(path) != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path, timeout=5, isolation_level=None)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        version = self.db.execute("PRAGMA user_version").fetchone()[0]
        if version not in (0, 1, 2):
            self.db.close()
            raise ValueError(f"Unsupported prototype schema version: {version}")
        self.db.executescript("""
        BEGIN IMMEDIATE;
        CREATE TABLE IF NOT EXISTS tasks(
            id INTEGER PRIMARY KEY, project TEXT NOT NULL, url TEXT NOT NULL,
            depth INTEGER NOT NULL CHECK(depth>=0), status TEXT NOT NULL DEFAULT 'pending'
                CHECK(status IN ('pending','running','completed','failed','blocked','skipped')),
            token TEXT, expires REAL, error TEXT, attempts INTEGER NOT NULL DEFAULT 0,
            UNIQUE(project,url));
        CREATE INDEX IF NOT EXISTS task_ready ON tasks(project,status,depth,id);
        CREATE TABLE IF NOT EXISTS versions(
            id INTEGER PRIMARY KEY, project TEXT NOT NULL, url TEXT NOT NULL,
            sha TEXT NOT NULL, title TEXT NOT NULL, text TEXT NOT NULL,
            encoding TEXT NOT NULL, recorded_at REAL NOT NULL, UNIQUE(project,url,sha));
        CREATE TABLE IF NOT EXISTS links(
            version_id INTEGER NOT NULL REFERENCES versions(id),
            url TEXT NOT NULL, kind TEXT NOT NULL, label TEXT NOT NULL,
            PRIMARY KEY(version_id,url,kind,label));
        CREATE TABLE IF NOT EXISTS link_occurrences(
            version_id INTEGER NOT NULL REFERENCES versions(id),
            url TEXT NOT NULL, kind TEXT NOT NULL, label TEXT NOT NULL,
            href_raw TEXT NOT NULL, fragment TEXT NOT NULL,
            PRIMARY KEY(version_id,url,kind,label,href_raw,fragment));
        PRAGMA user_version=2;
        COMMIT;
        """)

    def close(self):
        self.db.close()

    @contextmanager
    def _write(self):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            yield
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise

    def enqueue(self, project, url, depth=0):
        with self._write():
            cursor = self.db.execute(
                "INSERT INTO tasks(project,url,depth) VALUES(?,?,?) ON CONFLICT(project,url) DO NOTHING",
                (project, url, depth))
            self.db.execute(
                "UPDATE tasks SET depth=? WHERE project=? AND url=? AND status='pending' AND depth>?",
                (depth, project, url, depth))
            return cursor.rowcount == 1

    def claim(self, project, lease_seconds=120):
        if lease_seconds <= 0:
            raise ValueError("lease_seconds must be positive")
        with self._write():
            now = time.time()
            self.db.execute("""
                UPDATE tasks SET status='pending',token=NULL,expires=NULL,error='lease_expired'
                WHERE project=? AND status='running' AND expires<=?
                """, (project, now))
            task = self.db.execute("""
                SELECT id,url,depth FROM tasks WHERE project=? AND status='pending'
                ORDER BY depth,id LIMIT 1""", (project,)).fetchone()
            if task is None:
                return None
            token = uuid.uuid4().hex
            self.db.execute("""UPDATE tasks SET status='running', token=?, expires=?,
                              attempts=attempts+1 WHERE id=?""",
                            (token, now + lease_seconds, task["id"]))
            return dict(task) | {"token": token}

    def finish(self, task_id, token, *, status="completed", error=None):
        if status not in {"completed", "failed", "blocked", "skipped"}:
            raise ValueError(f"Unsupported terminal status: {status}")
        with self._write():
            cur = self.db.execute("""
                UPDATE tasks SET status=?,error=?,token=NULL,expires=NULL
                WHERE id=? AND token=? AND status='running' AND expires>?
                """, (status, error, task_id, token, time.time()))
            return cur.rowcount == 1

    def retry(self, project):
        with self._write():
            return self.db.execute("""UPDATE tasks SET status='pending',error=NULL
                                      WHERE project=? AND status='failed'""", (project,)).rowcount

    def _record_page(self, project, url, sha, title, text, encoding, links):
        cur = self.db.execute("""
            INSERT INTO versions(project,url,sha,title,text,encoding,recorded_at)
            VALUES(?,?,?,?,?,?,?) ON CONFLICT(project,url,sha) DO NOTHING
            """, (project, url, sha, title, text, encoding, time.time()))
        version = self.db.execute("SELECT id FROM versions WHERE project=? AND url=? AND sha=?",
                                  (project, url, sha)).fetchone()[0]
        self.db.executemany("INSERT OR IGNORE INTO links VALUES(?,?,?,?)", (
            (version, link["url"], link["kind"], link["label"]) for link in links))
        self.db.executemany("INSERT OR IGNORE INTO link_occurrences VALUES(?,?,?,?,?,?)", (
            (version, link["url"], link["kind"], link["label"], link.get("href_raw", ""),
             link.get("fragment", "")) for link in links))
        return cur.rowcount == 1

    def record_page(self, project, url, sha, title, text, encoding, links):
        with self._write():
            return self._record_page(project, url, sha, title, text, encoding, links)

    def complete_page(self, project, task, sha, parsed, destinations):
        """Fence stale workers and commit page, links, children and status together."""
        with self._write():
            cur = self.db.execute("""
                UPDATE tasks SET status='completed', error=NULL, token=NULL, expires=NULL
                WHERE id=? AND project=? AND url=? AND token=? AND status='running' AND expires>?
            """, (task["id"], project, task["url"], task["token"], time.time()))
            if cur.rowcount != 1:
                return False
            self._record_page(project, task["url"], sha, parsed["title"], parsed["text"],
                              parsed["encoding"], parsed["links"])
            self.db.executemany(
                "INSERT INTO tasks(project,url,depth) VALUES(?,?,?) ON CONFLICT(project,url) DO NOTHING",
                ((project, url, task["depth"] + 1) for url in destinations))
            return True

    def links(self, project):
        return [dict(row) for row in self.db.execute("""
            SELECT v.url AS parent_url,v.sha AS parent_sha,o.url,o.kind,o.label,o.href_raw,o.fragment
            FROM link_occurrences o JOIN versions v ON v.id=o.version_id
            WHERE v.project=? ORDER BY v.id,o.url,o.href_raw,o.label
        """, (project,))]

    def status(self, project):
        states = dict.fromkeys(("pending", "running", "completed", "failed", "blocked", "skipped"), 0)
        states.update(dict(self.db.execute(
            "SELECT status,COUNT(*) FROM tasks WHERE project=? GROUP BY status", (project,))))
        states["page_versions"] = self.db.execute(
            "SELECT COUNT(*) FROM versions WHERE project=?", (project,)).fetchone()[0]
        return states

    def pages(self, project):
        return [dict(row) for row in self.db.execute(
            "SELECT url,sha,title,text,encoding FROM versions WHERE project=? ORDER BY id", (project,))]

    def verify(self):
        integrity = [row[0] for row in self.db.execute("PRAGMA integrity_check")]
        foreign_keys = [list(row) for row in self.db.execute("PRAGMA foreign_key_check")]
        return {"ok": integrity == ["ok"] and not foreign_keys,
                "integrity": integrity, "foreign_key_errors": foreign_keys}
