"""Read-only, size-first, byte-identical review. 只读扫描。结果写到标准输出。"""
import argparse
from collections import defaultdict
import hashlib
import json
import os
from pathlib import Path
import sys


def identity(path):
    st = path.stat()
    return (st.st_dev, st.st_ino or str(path)), st.st_size, st.st_mtime_ns, st.st_nlink


def scan(roots):
    by_size = defaultdict(dict)
    names = defaultdict(list)
    skipped = []
    errors = []
    aliases = []
    seen = set()
    for root in roots:
        root = Path(root).resolve(strict=True)
        if not root.is_dir():
            raise ValueError(f"Not a directory / 需要目录: {root}")
        for base, dirs, files in os.walk(root, onerror=lambda e: errors.append(str(e))):
            leaf_names = set(files)
            for name in sorted(dirs + files):
                p = Path(base) / name
                try:
                    if (p.is_symlink() or getattr(p.lstat(), "st_file_attributes", 0) & 1024
                            or (name in dirs and name in {".git", "_meta", "__pycache__"})):
                        if name in dirs:
                            dirs.remove(name)
                        skipped.append(str(p))
                    elif name in leaf_names and p.is_file() and p not in seen:
                        key, size, mtime, nlink = identity(p)
                        seen.add(p)
                        names[key].append(p)
                        if key not in by_size[size]:
                            by_size[size][key] = (p, mtime, nlink)
                        else:
                            aliases.append(dict(path=str(p), shares_with=str(names[key][0])))
                except OSError as exc:
                    if name in dirs:
                        dirs.remove(name)
                    errors.append(str(exc))
    groups = []
    for size, entries in by_size.items():
        if len(entries) < 2:
            continue
        buckets = defaultdict(list)
        for key, (path, mtime, nlink) in entries.items():
            try:
                digest = hashlib.sha256()
                with path.open("rb") as stream:
                    for chunk in iter(lambda: stream.read(1 << 20), b""):
                        digest.update(chunk)
                if identity(path) != (key, size, mtime, nlink):
                    errors.append("Changed during scan / 扫描时发生变化: " + str(path))
                    continue
                buckets[digest.hexdigest()].append((path, nlink))
            except OSError as exc:
                errors.append(str(exc))
        for sha, matches in buckets.items():
            if len(matches) < 2:
                continue
            # The first root has priority. No path is cleared for deletion.
            keep = matches[0][0]
            review = [dict(path=str(p), link_count=n, bytes=size, references="unchecked",
                           status="protect-linked" if n > 1 else "manual-review") for p,n in matches[1:]]
            groups.append(dict(sha256=sha, proposed_keep=str(keep), review=review))
    return dict(groups=groups, same_file_aliases=aliases, skipped=skipped, errors=errors,
                candidate_bytes=sum(q["bytes"] for g in groups for q in g["review"] if q["link_count"] == 1))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("roots", nargs="+", help="Preferred library first / 优先保留的库放在首位")
    try:
        result = scan(cli.parse_args().roots)
    except (ValueError, OSError) as exc:
        cli.error(str(exc))
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(2 if result["errors"] else 0)
