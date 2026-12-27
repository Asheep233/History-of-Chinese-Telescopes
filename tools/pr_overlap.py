"""Read-only overlap report for locally fetched PR heads."""
import argparse
import subprocess
from collections import defaultdict
from pathlib import Path


def git(*args):
    return subprocess.check_output(["git", *args], cwd=Path(__file__).resolve().parents[1])


def resolve(ref):
    return git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}").strip().decode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base")
    parser.add_argument("heads", nargs="+")
    args = parser.parse_args()
    paths = defaultdict(list)
    try:
        base = resolve(args.base)
        print("BASE", base)
        for name in dict.fromkeys(args.heads):
            head = resolve(name)
            files = git("diff", "--no-renames", "--name-only", "-z", base + "..." + head).split(b"\0")[:-1]
            print(name, head, len(files), "paths")
            for path in files:
                paths[path].append(name)
    except subprocess.CalledProcessError:
        parser.error("Cannot compare refs. Fetch missing refs or deepen history before retrying.")
    shared = sorted(path for path, refs in paths.items() if len(refs) > 1)
    for path in shared:
        print(repr(path.decode("utf-8", "backslashreplace")), *paths[path])
    print(len(shared), "shared paths. Review dependencies and run merge tests separately.")


if __name__ == "__main__":
    main()
