# local-aigc-agent-ops

[简体中文](./README.md) | **English**

> **Experience reuse & local asset ops for long-chain creative production**: keep workflows, parameters, criteria, assets, and trade-offs findable, verifiable, and cleanly retireable across disposable AI sessions—instead of starting from scratch or letting your rules rot.

---

## What the Daily Work Looks Like & Where It Breaks

This repository was forged from two recurring long-chain local creative pipelines:

- **AI Song Covers**: pick song & lyrics/score → generate cover with YuE2 → voice conversion & pitch shift → vocal tuning & mixing → subtitle forced alignment → cover art / visuals → export. Which phrase needs pitch adjustment, how pitch shift behaves when accompaniment is fixed vs. transposed, mix gain targets, and subtitle lead frames are all discovered by trial and error.
- **AI Video (e.g., MiniMax H3 multi-window shorts)**: storyboard → per-window prompting → reference image binding → windowed generation → render → upscale comparison → cutting → frame-by-frame review. Which reference governs which window, why one stable 1080p upscale beat 8 others, and why a second door appeared at frame 2447 after automated checks passed are only discovered mid-production.

Both share the same reality: **many stages, many parameters, heavy media assets, multi-day work, and frequent rework**. The bottleneck isn't finishing in one sitting—it's that **every AI session is disposable**. Come back the next day, open a fresh window, or switch clients, and the next session tends to:

1. Forget what was already tested, repeat dead ends, and re-propose rejected branches;
2. Find files on disk without knowing which version was adopted or which note is stale;
3. Treat a casual one-off remark, an outdated local README, or an AI guess as an iron law;
4. Duplicate the same reference image across dozens of experiment folders until no one dares clean up.

> Even if you only ever use a single AI agent, every one of these failure modes still hits as soon as a project spans multiple days; switching between multiple clients simply exposes them sooner.

---

## 5 Core Guardrails

Most agent repos focus on giving AI *more* memory. This repo focuses on the other half—**preventing rule rot and context pollution**:

| Guardrail | Failure Mode Prevented | Real-World Trigger |
| :--- | :--- | :--- |
| **Instruction Strength (P1 Rule / P2 Criterion / P3 One-Off)** | Stops AI from promoting a casual one-time parameter into a permanent iron law | A one-off "sample 1 frame every 0.5s" remark became a global rule and caused missed hard cuts in transition analysis ([Lesson 01](./docs/en/LESSONS.md#01-a-casual-one-off-request-became-a-permanent-iron-law)) |
| **Physical Deprecation (Marked ≠ Retired)** | Stops stale rules and old skills from being auto-loaded back into context | A retired skill marked "deprecated" in 3 places still sat in `skills/` ready to load; fix: **move retired skills out of scan directories, and move superseded conclusions in full to `DEPRECATED.md` leaving only a 1-line pointer** ([Lesson 02](./docs/en/LESSONS.md#02-marked-deprecated--retired-stale-files-in-scan-paths-still-get-loaded)) |
| **Evidence Tiers (A1–C) & "Local File ≠ Official"** | Stops AI from trusting stale local READMEs or presenting community folklore as official specs | Community folklore ("+12 semitones") was written as an official rule; a stale local README was used to contradict live GitHub docs ([Lesson 04](./docs/en/LESSONS.md#04-community-folklore-and-stale-local-readmes-presented-as-official-rules)) |
| **Single Truth + Single Owner + Per-Skill Linking** | Stops multi-client skill drift, contradictory rules, and hiding native client skills | Replacing whole `skills/` folders would have hidden 2 / 31 / 34 native skills across 3 clients; switched to per-skill junctions/symlinks ([Lesson 03](./docs/en/LESSONS.md#03-whole-folder-symlinks-nearly-hid-dozens-of-native-skills)) |
| **Single-Master Asset Pool + Hard Links + Review-First Cleanup** | Stops asset sprawl, wasted disk space, and breaking old projects during cleanup | A duplicate scan found 831 candidates (~1.5 GiB), yet **402 were still referenced** by scripts or records—blind deletion would have broken past work ([Lesson 06](./docs/en/LESSONS.md#06-402-of-831-duplicate-candidates-were-still-referenced)) |

One boundary holds it all together: **humans make low-friction decisions** (drop finals into `00-Inbox/`, pick human-searchable names, approve cleanup lists), while **agents do the high-friction maintenance** (indexing, SHA-256 hashing, reference checks, cross-links).

---

## Core Layout: Five Everyday Workspaces

Separated by **access pattern and lifecycle**, not by software or topic (for the 8 design principles and full disk-level technical path, see [Principles & Technical Path](./docs/en/appendix/ARCHITECTURE.md)):

```text
New AI Session Starts (context is disposable)
   │
   ▼
[1. Entry Pointer]    Tiny auto-loaded MEMORY.md (1–2 lines of paths, zero prose)
   │
   ├──▶ [2. Shared Hub]      Single-source INDEX.md + skills/ (linked per-skill) + conclusions (with asof & expiry)
   ├──▶ [3. Project State]   _project.md (adopted table / retired branches / next step) + 15-records/
   ├──▶ [4. Private Memory]  Each agent's native memory dir (never force-merged)
   └──▶ [5. Asset Pool]      Single-master _Library/ + offline HTML browser + same-volume hard links
```

| Workspace | What Lives Here | Core Rule |
| :--- | :--- | :--- |
| **Entry Pointer** | 1–2 lines pointing to Shared Hub and active `_project.md` | Routes only, never paste long prose into entry files |
| **Shared Hub** | `INDEX.md`, canonical `skills/`, reusable conclusions, `DEPRECATED.md` | Single source of truth + single owner; every conclusion has an expiry condition |
| **Private Memory** | Per-agent preferences and recent session context | Keep each client's native format untouched |
| **Project State** | `_project.md` handoff card, adopted table, retired branches, `00–90` folders | Find the current version via the adopted table, never by folder timestamps |
| **Asset Pool** | Reusable character sheets, scenes, props, audio, and video finals | Single master copy, save-as-new instead of overwriting, SHA-256 drift checks |

> Optional: If you write formal post-project retrospectives with traceable primary sources, see the optional [Project Retrospective Knowledge Base](./docs/en/appendix/KNOWLEDGE_BASE.md) (`raw / wiki / reports`). Skip it completely if you don't run formal retrospectives.

---

## 30-Second Quick Start

### 1. Try the Offline Asset Browser (Zero Dependencies)

Open [tools/asset-browser-demo/asset-browser.html](./tools/asset-browser-demo/asset-browser.html) directly in your browser. Search `Hero`, `后台`, or `01_Hero`, click cards to preview, and copy paths with one click. No backend, no uploads.

### 2. Initialize Your Own Personal Asset Pool (Outside the Repo)

```bash
python tools/check_env.py                          # Read-only check for Python / Pillow / FFmpeg
python tools/init_library.py /path/to/_Library     # Creates a blank library (refuses to overwrite)
python /path/to/_Library/refresh_catalog.py        # Builds WebP thumbnails & offline catalog.js
```

### 3. Tailor a Minimal Setup with Your Local Agent (Recommended)

Do not copy this repo's paths or rules verbatim. Paste [docs/en/BOOTSTRAP_PROMPT.md](./docs/en/BOOTSTRAP_PROMPT.md) into your local agent (Claude Code, Codex, Cursor, WorkBuddy, Gemini Bridge, etc.). It will inspect your environment read-only, ask at most 5 questions, and build only the layers you actually need.

### 4. Run Tool Regression Tests

```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
```

---

## Ready-to-Use Tools

Every script defaults to **read-only inspection** or a **single explicit action**, with zero hardcoded local paths (see [tools/README.en.md](./tools/README.en.md)):

| Tool | Purpose | Platform |
| :--- | :--- | :--- |
| [tools/asset-browser-demo/](./tools/asset-browser-demo/) | Single-file offline visual asset browser + incremental SHA-256 catalog refresher | All |
| [tools/init_library.py](./tools/init_library.py) | Initialize a clean personal asset library outside the repo | All |
| [tools/link-skills.ps1](./tools/link-skills.ps1) | Per-skill Windows junction linker / safe unlinker (`-DryRun`, conflict protection) | Windows |
| [tools/link-skills.sh](./tools/link-skills.sh) | Per-skill symlink linker / safe unlinker (`--dry-run`, conflict protection) | macOS / Linux |
| [tools/review_duplicates.py](./tools/review_duplicates.py) | Read-only duplicate scanner distinguishing hard links from copies (JSON output) | All |
| [tools/check_env.py](./tools/check_env.py) | Read-only environment check for Python / Pillow / FFmpeg / linking | All |

---

## Documentation Map

| Doc | What It Covers |
| :--- | :--- |
| [Practical Guide](./docs/en/GUIDE.md) | Complete handbook: 5 workspaces, Knowledge Hygiene (A1–C / P1–P3 / expiry / physical deprecation), session handoff, asset pool, and staged rollout |
| [Lessons Learned](./docs/en/LESSONS.md) | 7 real failure cases and the lightweight guardrails that stopped them from repeating |
| [Bootstrap Prompt](./docs/en/BOOTSTRAP_PROMPT.md) | Copy-paste prompt to let your local agent design a minimal setup for your machine |
| [Case Study: 15-Window Short](./examples/en/shunlu-15-window-production-review.md) | End-to-end production review of a 15-window AI short film from prompting to QA and upscaling trade-offs |
| `templates/` | Starter templates for `INDEX`, `DEPRECATED`, `_project.md`, conclusions, and optional wiki |
| **Appendices** | [Principles & Technical Path](./docs/en/appendix/ARCHITECTURE.md) (8 principles, concurrent writes & data flow) · [Evolution History](./docs/en/appendix/HISTORY.md) (20+ incidents) · [Retrospective Knowledge Base](./docs/en/appendix/KNOWLEDGE_BASE.md) |

---

## Scope

- **Best fit**: Single-workstation, multi-stage creative production (AI song covers, AI video, image/comic pipelines, long-form media) where projects span days and experience needs to be reused across projects (single-agent or multi-client).
- **Not a fit**: 5-minute throwaway tests; multi-machine bidirectional cloud sync folders like OneDrive/Dropbox (hard links and local paths break); pure software codebases (use standard Git workflows).

---

## License

Inspired by community knowledge management practices and `llm-wiki`, distilled from long-term local AIGC production. All docs, templates, and scripts are released under the [MIT License](./LICENSE).
