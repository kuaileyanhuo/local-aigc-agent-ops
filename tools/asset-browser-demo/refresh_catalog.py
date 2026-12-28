"""Build a local catalog. 只写本地目录、缓存和预览。"""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import wave
from io import BytesIO

try:
    from PIL import Image, ImageOps, features
    can_pil = features.check("webp") and hasattr(Image, "Resampling")
except (ImportError, OSError):
    can_pil = False

LIB = Path(__file__).resolve().parent
HERE = LIB / "_meta"
THUMBS = HERE / "thumbs"
CACHE = HERE / "cache.json"
GROUPS = ("Characters", "Scenes", "Props", "Poses", "Video", "Audio", "00-Inbox")
KINDS = {**{s: "video" for s in (".mp4", ".mov", ".mkv", ".webm")}, **{s: "audio" for s in (".wav", ".flac", ".mp3", ".m4a")},
         **{s: "image" for s in (".png", ".jpg", ".jpeg", ".bmp", ".webp", ".gif")}}
SCHEMA = 1


def write_generated(dest, content):
    # 所有输出均在管理目录中。中断时保留上一次成功生成的目录。
    if dest.parent not in (HERE, THUMBS):
        raise ValueError("Invalid output directory / 超出工具输出目录")
    with tempfile.NamedTemporaryFile(dir=dest.parent, suffix=".tmp", delete=False) as out:
        out.write(content)
    os.replace(out.name, dest)


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def stamp(path):
    s = path.stat()
    return [s.st_size, s.st_mtime_ns, s.st_dev, s.st_ino]


def discover_ffmpeg():
    choices = [os.getenv("FFMPEG_BIN"), shutil.which("ffmpeg")]
    for candidate in choices:
        if not candidate:
            continue
        exe = Path(candidate)
        probe = exe.with_name("ffprobe" + exe.suffix)
        if not probe.is_file():
            probe = Path(shutil.which("ffprobe") or "ffprobe")
        if exe.is_file() and probe.is_file():
            return exe, probe
    return None, None


FFMPEG, FFPROBE = discover_ffmpeg()


def run_tool(tool, *argv):
    if not tool:
        raise RuntimeError("Need Pillow for images or FFmpeg + ffprobe / 找不到媒体工具")
    r = subprocess.run([str(tool), "-v", "error", *map(str, argv)], capture_output=True, timeout=90)
    if r.returncode:
        raise RuntimeError(r.stderr.decode("utf8", errors="replace")[-240:] or "Cannot read media / 无法解析媒体")
    return r.stdout


def thumb_from_pillow(path):
    with Image.open(path) as original:
        im = ImageOps.exif_transpose(original)
        width, height = im.size
        im.thumbnail((740, 560), Image.Resampling.LANCZOS)
        if im.mode != "RGB":
            if "A" in im.getbands() or "transparency" in im.info:
                layer = Image.new("RGB", im.size, "#faf9f6")
                im = im.convert("RGBA")
                layer.paste(im, mask=im.getchannel("A"))
                im = layer
            else:
                im = im.convert("RGB")
        out = BytesIO()
        im.save(out, format="WEBP", quality=83, method=3)
        return width, height, out.getvalue()


def media(path, kind, thumb):
    w = h = rate = 0
    dur = 0.0
    picture = None
    if kind == "image" and can_pil:
        w, h, picture = thumb_from_pillow(path)
    elif path.suffix.lower() == ".wav":
        with wave.open(str(path), "rb") as clip:
            rate = clip.getframerate()
            dur = clip.getnframes() / rate
    else:
        target = "a:0" if kind == "audio" else "v:0"
        info = json.loads(run_tool(FFPROBE, "-select_streams", target, "-show_entries",
                          "stream=width,height,sample_rate:format=duration", "-of", "json", path))
        stream = info["streams"][0]
        if kind != "image":
            dur = float(info["format"]["duration"])
        if kind == "audio":
            rate = int(stream["sample_rate"])
        else:
            w, h = int(stream["width"]), int(stream["height"])
            seek = ["-ss", str(round(dur * .435, 3))] if kind == "video" else []
            scale = min(1.0, 740 / w, 560 / h)
            size = f"scale={max(1,round(w*scale))}:{max(1,round(h*scale))}:flags=lanczos"
            picture = run_tool(FFMPEG, "-nostdin", *seek, "-i", path, "-map", "0:v:0",
                               "-an", "-frames:v", "1", "-vf", size, "-c:v", "libwebp",
                               "-quality", "83", "-f", "image2pipe", "-")
    if kind != "audio":
        if not picture or picture[:4] != b"RIFF" or picture[8:12] != b"WEBP":
            raise ValueError("Thumbnail failed / 缩略图生成失败")
        write_generated(thumb, picture)
    return dict(w=w, h=h, dur=round(dur, 2), rate=rate)


def load_cache():
    try:
        data = json.loads(CACHE.read_text("utf-8"))
        if data.get("version") == SCHEMA and isinstance(data["files"], dict):
            return data["files"]
    except (OSError, KeyError, ValueError, TypeError, AttributeError):
        pass
    return {}


def link(p):
    return p.is_symlink() or getattr(p.lstat(), "st_file_attributes", 0) & 1024


def gather():
    for group in GROUPS:
        base = LIB / group
        if not base.is_dir() or link(base):
            continue
        for folder, dirs, names in os.walk(base):
            parent = Path(folder)
            dirs[:] = sorted(s for s in dirs if not link(parent / s))
            for name in sorted(names):
                f = parent / name
                if f.suffix.lower() in KINDS and not link(f) and f.is_file():
                    yield f


def records():
    by_path, by_hash = {}, {}
    for i, rec in enumerate(json.loads((HERE / "catalog_meta.json").read_text("utf-8-sig"))):
        key = rec.get("sha256", "").lower()
        rel = rec["rel"]
        if rel in by_path or (key and (not re.fullmatch("[a-f0-9]{64}", key) or key in by_hash)):
            raise ValueError("Duplicate or invalid registration / 重复或错误登记")
        by_path[rel] = rec
        rec["order"] = i
        if key:
            by_hash[key] = rec
    return by_path, by_hash


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--verify", action="store_true", help="Rehash originals / 重算全部原件摘要")
    cli.add_argument("--rebuild", action="store_true", help="Rebuild previews / 重建全部预览")
    opt = cli.parse_args()
    if LIB.name == "asset-browser-demo" and (LIB.parent / "init_library.py").is_file():
        cli.error("Read-only demo / 这是演示目录。Run python tools/init_library.py <new-folder> from the repository root.")
    if link(HERE) or (THUMBS.exists() and link(THUMBS)):
        cli.error("Use a regular _meta folder / 请使用普通管理目录")
    THUMBS.mkdir(exist_ok=True)
    paths, hashes = records()
    cache = {} if opt.rebuild else load_cache()
    rows, issues, seen, updated = [], [], {}, {}
    stats = Counter()
    for f in sorted(gather(), key=lambda s: s.relative_to(LIB).as_posix() not in paths):
        rel = f.relative_to(LIB).as_posix()
        try:
            state = stamp(f)
            prev = cache.get(rel, {})
            if not opt.verify and prev.get("stamp") == state and re.fullmatch("[a-f0-9]{64}", prev.get("hash", "")):
                sha = prev["hash"]
            else:
                sha = digest(f)
                stats["hashed"] += 1
            at_path = paths.get(rel)
            if at_path and at_path.get("sha256") and at_path["sha256"].lower() != sha:
                issues.append("Content changed / 登记内容已变，暂不展示: " + rel)
                continue
            if sha in seen:
                issues.append(f"Duplicate / 同内容: {rel} = {seen[sha]}")
                updated[rel] = dict(stamp=state, hash=sha)
                continue
            rec = hashes.get(sha) or at_path or {}
            if rec and rec["rel"] != rel:
                issues.append(f"Confirm move / 核对新路径: {rec['rel']} -> {rel}")
            if at_path and not at_path.get("sha256"):
                issues.append("Path only / 仅按路径登记，未锁定内容: " + rel)
            if rec.get("legacy_rel"):
                old = LIB / rec["legacy_rel"]
                if not old.is_file() or not f.samefile(old):
                    issues.append("Hard link changed / 历史硬链接已分开或缺失: " + rel)
            kind = KINDS[f.suffix.lower()]
            thumb = THUMBS / (sha + ".webp")
            media_info = prev.get("media", {}) if prev.get("hash") == sha else {}
            if (set(media_info) != {"w", "h", "dur", "rate"} or
                    (kind != "audio" and (not thumb.is_file() or prev.get("preview") != stamp(thumb)))):
                media_info = media(f, kind, thumb)
                stats["decoded"] += 1
            if state != stamp(f):
                raise ValueError("Changed during scan")
            updated[rel] = dict(stamp=state, hash=sha, media=media_info,
                                preview=None if kind == "audio" else stamp(thumb))
            w, h = media_info["w"], media_info["h"]
            shape = "" if not w else ("Square" if w == h else ("Landscape" if w > h else "Portrait"))
            parts = rel.split("/")
            category = "Inbox" if parts[0] == "00-Inbox" else parts[0]
            rows.append(dict(id=sha[:16], hash=sha, title=rec.get("title", f.stem),
                             cat=category, sub=parts[1] if len(parts)>2 else category,
                             tags=rec.get("tags", []), aliases=rec.get("aliases", []),
                             project=rec.get("project", ""), rel=rel, mode=shape, type=kind,
                             fmt=f.suffix[1:].upper(), bytes=state[0], **media_info,
                             preview="" if kind == "audio" else thumb.relative_to(LIB).as_posix(),
                             order=rec.get("order", len(paths))))
            seen[sha] = rel
        except Exception as err:
            # Never serialize exception strings. Libraries can include absolute machine paths.
            issues.append(f"{type(err).__name__}: {rel} (check file and dependencies / 检查文件和依赖)")
    for rel, rec in paths.items():
        if rel not in updated and rec.get("sha256", "").lower() not in seen and not (LIB / rel).is_file():
            issues.append("Missing / 缺少原件: " + rel)
    rows.sort(key=lambda row: (row.pop("order"), row["rel"]))
    if len({r["id"] for r in rows}) != len(rows):
        cli.error("Short ID conflict / 短标识冲突")
    def encode(value):
        return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode()
    write_generated(CACHE, encode({"version": SCHEMA, "files": updated}))
    write_generated(HERE / "catalog.js", b"window.ASSETS=" + encode(dict(rows=rows, issues=issues)) + b";\n")
    print(f"Assets / 素材 {len(rows)}   Hashed / 重算 {stats['hashed']}   Decoded / 解码 {stats['decoded']}   Review / 复核 {len(issues)}")
    for line in issues:
        print(line)
    return 2 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
