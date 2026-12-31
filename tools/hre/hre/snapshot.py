"""Incremental private object pool, immutable snapshot manifests."""
from pathlib import Path
import json
from .archive import BlobStore, digest
from .research import rebuild, connect


def backup(root, dest):
    source = BlobStore(root/'objects')
    pool = BlobStore(dest/'objects')
    log = (root/'events.jsonl').read_bytes()
    hashes = {r['blob'] for r in map(json.loads,log.splitlines()) if r.get('blob')}
    for h in hashes:
        assert_hash = pool.put(source.get(h))
        if assert_hash != h or digest(pool.get(h)) != h:
            raise ValueError('backup mismatch')
    return pool.put(log)


def restore(dest, snapshot, target):
    pool = BlobStore(dest/'objects')
    log = pool.get(snapshot)
    target.mkdir(parents=True, exist_ok=False)
    out = BlobStore(target/'objects')
    for r in map(json.loads,log.splitlines()):
        if r.get('blob'):
            out.put(pool.get(r['blob']))
    (target/'events.jsonl').write_bytes(log)
    if any('host' in json.loads(line) and 'stop' in json.loads(line) for line in log.splitlines()):
        from .industry import build, audit
        stats = build(target)
        audit(target)
        return stats
    db = connect(target)
    try:
        result = rebuild(target, db)
        if db.execute('pragma integrity_check').fetchone()[0] != 'ok':
            raise ValueError('integrity')
        return result
    finally:
        db.close()


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    p.add_argument('pool',type=Path)
    p.add_argument('--restore')
    a = p.parse_args()
    print(restore(a.pool,a.restore,a.root) if a.restore else backup(a.root,a.pool))
