# Practical Guide: Experience Reuse & Local Asset Ops

[简体中文](../zh/GUIDE.md) | [Back to Home](../../README.en.md) | [Lessons Learned](./LESSONS.md) · [Bootstrap Prompt](./BOOTSTRAP_PROMPT.md) · [Principles & Technical Path](./appendix/ARCHITECTURE.md)

> One consolidated operational handbook covering **how to route entry pointers, keep AI rules from rotting, resume work cleanly across sessions, manage reusable local assets, and adopt the system one layer at a time**. Don't add a guardrail for a failure mode you haven't hit yet.

---

## 1. Five Everyday Workspaces

Split by **access pattern, authority, and lifecycle**—not by software or project topic:

| Workspace | Suggested Path | What Lives Here | Maintenance Rule |
| :--- | :--- | :--- | :--- |
| **Entry Pointer** | Each agent's auto-loaded `MEMORY.md` | 1–2 lines pointing to Shared Hub and current `_project.md` | Pointers only, never paste long prose |
| **Shared Hub** | `<SHARED_ROOT>/` | `INDEX.md`, `ALIAS.md`, canonical `skills/`, reusable conclusions, `DEPRECATED.md` | **Single truth + single owner**, shared across clients |
| **Private Memory** | Each agent's native memory dir | Personal preferences, recent chat context | **Never force-merge formats**; only add a 1-line entry pointer |
| **Project State** | `<ASSETS_ROOT>/<YYYY-WorkName>/` | `_project.md` handoff card, adopted table, retired branches, `15-records/` | Externalize state to disk; find current version via adopted table |
| **Asset Pool** | `<ASSETS_ROOT>/_Library/` | Reusable characters, scenes, props, poses, audio, video finals | Single master + offline browser + same-volume hard links |

Minimal onboarding for any new AI agent—add one line to its global entry file:

```markdown
To resume work, read `<PROJECT_ROOT>/_project.md`. For methods, aliases, tools, or new projects, start at `<SHARED_ROOT>/INDEX.md`.
```

> **Optional Retrospective Archive**: If you write formal post-project reviews with primary-source traceability, see [Retrospective Knowledge Base](./appendix/KNOWLEDGE_BASE.md). Day-to-day reuse is handled directly by skills, conclusions, and `_project.md`.

---

## 2. Single Source of Truth, Single Owner & Per-Skill Linking

### 2.1 One Capability, One Canonical Copy

Keep exactly one copy of any skill or spec; everywhere else uses a path pointer or filesystem link. When resolving suspected duplicates, check in order:
1. The canonical path registered in `INDEX.md`;
2. Whether `SKILL.md` actually exists (guards against empty stub directories);
3. Modification time, content hash, and which active workflows reference it.

### 2.2 Link Individual Skills—Never Replace the Whole `skills/` Folder

Replacing an agent's entire `skills/` directory with a symlink hides its built-in native skills. Link each shared skill individually so shared and native skills coexist:
- **Windows (PowerShell 7)**: [tools/link-skills.ps1](../../tools/link-skills.ps1) (`-DryRun`, conflict preservation, safe `-Unlink` without recursive deletion).
- **macOS / Linux**: [tools/link-skills.sh](../../tools/link-skills.sh) (`--dry-run`, conflict preservation, safe `--unlink` using `rm` without `-r`).

### 2.3 One Topic, One Owner (Owner Table)

Having a single copy of each skill doesn't prevent *two different skills* from giving contradictory advice on the same topic. Maintain a short Owner Table so every domain criterion lives in exactly one skill—other skills may link to it, never restate it:

| Domain (Example) | Single Owner (Criteria Live Here) | Other Skills May Only Write |
| :--- | :--- | :--- |
| Voice conversion & pitch shift | `voice-convert` | Reference its output; never set mix gains |
| Mixing & mastering loudness | `audio-mix-chain` | Reference loudness targets |
| Subtitle visual styling | `subtitle-style` | Editing docs only say "add subtitles here" |
| Video storyboard prompting | `video-prompt-guide` | Story docs describe visual intent only |
| Timeline cutting & pacing | `timeline-edit` | VFX docs do not override cut points |

---

## 3. Knowledge Hygiene Protocol

### 3.1 Evidence Tiers (A1–C)

Tag every normative rule (parameters, bans, thresholds) with its source tier; always prefer higher tiers:

| Tier | Source | What It Proves | Rule |
| :--- | :--- | :--- | :--- |
| **A1** | Live official docs (or dated verbatim snapshot with URL) | Official definition, spec, and latest behavior | Highest trust; record fetch date |
| **A2** | Official interface contract (Schema / CLI `--help` / official examples) | Exact field names and semantics | Don't substitute UI defaults for contracts |
| **A3** | Multi-source authoritative tutorials | Valid parameter ranges and principles | Ranges, not rigid recipes |
| **B1** | Local source code / local README / `package.json` | **What version is installed on this machine** | Expires on upgrade; **local files are not A1**—official docs win on conflict |
| **B2** | Local benchmarks (with controls) | Behavior on this hardware and dataset | Must state expiry condition |
| **C** | Community tips / paraphrases / inferences | Debugging clues and starting points | Must be marked "non-official / empirical" |

### 3.2 Instruction Strength (P1–P3)

Stop AI from turning casual remarks into permanent laws:

| Level | Meaning | Writing Rule |
| :--- | :--- | :--- |
| **P1 Long-Term Rule** | Explicitly confirmed standing rule | Valid only within confirmed scope; approving once ≠ standing approval |
| **P2 Verifiable Criterion** | Measured threshold with check method & expiry | Must include `asof`, verification command, and expiry condition |
| **P3 One-Off Parameter** | Temporary requirement for a single task | Must be tagged "for this task only"; **never promote to a global rule** |

### 3.3 Four Required Fields for Reusable Conclusions

Every reusable conclusion needs four fields (missing any downgrades it to a lead):
- **`asof`**: date verified (e.g., `2026-12-10`)
- **Basis**: `official doc` / `measured` / `inference`
- **Verification**: executable command or exact reference point
- **Expiry condition**: what invalidates it (model upgrade, hardware change, new quantization)

### 3.4 Three-Check Conflict Rule

Before declaring two docs contradictory, check:
1. **Same unit?** (e.g., chars/sec vs. words/sec vs. onset rate)
2. **Same task/decision?**
3. **Same target/pipeline?**

Only opposite instructions under all three identical conditions count as a real conflict. Otherwise, document the applicability boundary instead of deleting one.

### 3.5 Physical Deprecation

Humans skip text labeled "deprecated"; agents auto-scanning directories still read it into context.
1. Move superseded conclusions **in full** to `DEPRECATED.md` (with original `asof`, basis, replacement, and reason).
2. Leave only a **one-line pointer** at the original spot—no strikethrough copies.
3. **Physically move** retired skills out of active `skills/` directories into archive backups.

---

## 4. Project State & Session Handoff

### 4.1 Project Folder Layout (On Demand—Skip for Quick Tests)

```text
<ASSETS_ROOT>/2026-WorkName/
├── _project.md         # Single entry point (handoff card, adopted table, retired branches)
├── 00-inputs/          # Original user inputs (read-only)
├── 10-generated/       # Project-specific shots/audio; reference global pool assets by path
├── 15-records/         # Storyboards, exact prompts, seeds, trade-offs, QA logs
├── 20-intermediates/   # Regenerable frames, temp transcodes, caches (never store unique masters)
├── 30-deliverables/    # Final exports, candidates, covers with adoption status
└── 90-archive/         # Retired branches and historical records
```

### 4.2 `_project.md` Handoff Card

Always locate the active version via `_project.md`, never by folder dates or file `mtime` (full template in [templates/project/_project.template.md](../../templates/project/_project.template.md)):
- **Current adopted version**: exact filename / path / version tag
- **Next concrete step**: which file to open or command to run
- **Adopted table**: stage, file/version, key params, QA status
- **Retired branches**: rejected options, why they failed, and what new evidence would justify revisiting
- **Open questions / unverified inferences**: kept separate from confirmed facts

When delegating to a sub-agent, pass a clean task brief (**goal, required input paths, hard constraints, acceptance criteria, and rejected branches not to retry**)—never dump the full chat transcript.

---

## 5. Single-Master Asset Pool & Cleanup Red Lines

1. **Human-searchable categories**: store only reusable finals under `<ASSETS_ROOT>/_Library/` (`Characters / Scenes / Props / Poses / Video / Audio`) with `00-Inbox/` as a drop zone.
2. **Offline visual browser**: run `refresh_catalog.py` to generate WebP thumbnails and `_meta/catalog.js`, then open `asset-browser.html` to search by name, tag, or legacy alias and copy paths.
3. **Save-as-new + SHA-256 drift detection**: never overwrite registered finals in place; `refresh_catalog.py` flags `Content changed` and broken `Hard link changed` entries for human review.
4. **Same-volume hard links**: link legacy project paths to the master file on the same disk so old scripts keep running with zero duplicate storage.
5. **Cleanup red lines**: always run [tools/review_duplicates.py](../../tools/review_duplicates.py) first, check both Markdown links and dynamic script references, get explicit per-batch approval, and **send deleted files to the OS Recycle Bin / Trash only**—never silent permanent deletion.

---

## 6. Staged Rollout (Start Where It Hurts Most)

| Stage | Do Only This | Done When |
| :--- | :--- | :--- |
| **0 · Entry** | Add a 1-line pointer in your agent's auto-loaded `MEMORY.md` | A new session finds your active project in 30 seconds |
| **1 · Project State** | Create `_project.md` for one active project | You can resume tomorrow without reading old chat logs |
| **2 · Shared Skills** | Move 1–2 frequent skills to a shared folder and link per-skill | Editing once updates all clients; old copies are moved out |
| **3 · Hygiene** | Tag your top 3 rules with Evidence Tier (A1–C), Strength (P1–P3), and Expiry | No more one-off remarks mutating into permanent laws |
| **4 · Asset Pool** | Run `init_library.py` and register your most-reused finals | You can find any master asset in the offline browser |
