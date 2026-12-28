# Offline Visual Asset Browser

[简体中文](./README.md)

A zero-backend, pure static local visual asset browser. Double-click `asset-browser.html` to browse thumbnails, search by human-readable name/tags/legacy filename, and copy local paths — no server, no network.

> The `tools/asset-browser-demo/` folder in this repository is a **read-only demo** (3 placeholder assets; the UI shows a demo notice and refuses to refresh). For real use, create your own library outside the repository with `tools/init_library.py`.

## Create a Personal Library

From the repository root:

```bash
python tools/init_library.py D:\Assets\_Library
```

- The target must be a **new directory that does not exist yet**, outside the repository and outside any Git repository (so private assets cannot be committed by accident).
- The script copies the browser and refresher, then creates empty groups: `Characters/`, `Scenes/`, `Props/`, `Poses/`, `Video/`, `Audio/`, `00-Inbox/`, `_meta/thumbs/`.
- It refuses existing paths or invalid locations and never overwrites anything.

Drop character sheets, scene plates, prop references, voice WAVs etc. into the matching folder — or just throw new finals into `00-Inbox/`.

## Daily Use

1. Put new finals into `00-Inbox/` or the right group folder.
2. Run the refresher:
   - On Windows double-click `refresh_catalog.cmd`, or run `python refresh_catalog.py`;
   - Optional flags: `--verify` (rehash every original for a full check), `--rebuild` (ignore cache, rebuild all previews).
   - The Windows `.cmd` tries `%ASSET_PYTHON%`, `py -3`, then `python`, requiring Python 3.10+.
3. Open `asset-browser.html` in that same folder and press F5.
4. The `中文 / English` button in the header toggles the language; default follows the browser locale.

## Asset Metadata (`_meta/catalog_meta.json`)

Each entry is an object; all keys are optional, and unregistered files still show up using their filename as title:

```json
{
  "rel": "Characters/DemoHero/HeroA-StageOutfit-Turnaround.png",
  "title": "HeroA - Stage Outfit Turnaround (角色四视图示例)",
  "tags": ["DemoProject", "Character", "Turnaround", "四视图"],
  "aliases": ["01_Hero_sheet.png", "Shot1 Pic1"],
  "project": "2026-Sample-Short",
  "sha256": "9d7e32b6f9ab15f8806b66c023d0e3cf1a4eedca50ac63a2718f090473414b50",
  "legacy_rel": "00-Inbox/old-location.png"
}
```

- `rel`: path relative to the library root (required; no duplicate paths).
- `sha256`: locks the content. If the original is overwritten or corrupted, refresh reports `Content changed` and skips that item.
- `legacy_rel`: old hardlink path. If it is no longer the same file, refresh reports `Hard link changed`.
- `aliases`: old filenames / storyboard labels for search.
- Run `--verify` after bulk edits for a full rehash check.

## What the Refresher Does

- Incremental cache keyed by `(path, size, mtime_ns, device, inode)`: unchanged files are neither rehashed nor re-decoded.
- Thumbnails are stored as separate `_meta/thumbs/<sha-prefix>.webp` files (inside 740×560), never Base64 inside `catalog.js`.
- Different paths with identical SHA-256 are reported as review items; nothing is moved or deleted automatically.
- A registered asset moved to a new path is matched back by SHA-256 and reported (`Confirm move`).
- Errors serialize only “exception type + relative path + hint”, never machine paths from raw exception text.
- Without Pillow, images fall back to FFmpeg thumbnailing; with neither, that item goes to the review list without stopping other files. WAV works via the standard library; other audio/video need `ffmpeg` and `ffprobe`.
- Exit code: 2 when any item needs review, 0 otherwise.

Supported images: `.png .jpg .jpeg .bmp .webp .gif`; video: `.mp4 .mov .mkv .webm`; audio: `.wav .flac .mp3 .m4a`.

## Requirements

- Required: Python 3.10+.
- Optional: `Pillow` for image thumbnails and WebP encoding (`pip install -r requirements.txt`). Without Pillow, image previews use FFmpeg.
- With neither: refresh still works; images/videos only record metadata and report hints in the review list.
- Set `FFMPEG_BIN` to point to an ffmpeg executable; `ffprobe` next to it or on `PATH` is picked up automatically.

## Quick Check

```bash
python tools/check_env.py
```

Read-only: reports Python, Pillow, FFmpeg and Windows junction support; installs nothing.

## Privacy & Git

- Demo and personal libraries are separated: `tools/asset-browser-demo/` only tracks an explicit whitelist of demo files; your personal library lives outside the repository and is not versioned.
- Thumbnails and the catalog stay local — never commit them to a public repository.