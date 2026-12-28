# Principles and Technical Path

[中文版](../../zh/appendix/ARCHITECTURE.md) | [Back to README](../../../README.en.md) | [Origin & Evolution](./HISTORY.md) · [Practical Guide](../GUIDE.md) · [Lessons Learned](../LESSONS.md)

> This document answers two questions: **why these mechanisms work (principles)** and **how they are built on an ordinary local filesystem (technical path)**.
> It is not a product you must adopt wholesale, but a set of designs you can trim: keep two layers, replace any implementation with your own tools; as long as the principles hold, the skeleton stands.

---

## 1. The Whole Picture

```
                       User / new session (context is one-off)
                                   │
                    ┌──────────────┴──────────────┐
                    │  Tiny auto-injected entry    │  ← pointers only, no full text
                    │  user-level MEMORY.md        │
                    └──────────────┬──────────────┘
                                   │
          ┌────────────────────────┼─────────────────────────┐
          ▼                        ▼                         ▼
   Shared L0 index            Project site               Domain / knowledge base
   INDEX.md                   _project.md                wiki/index.md
   capability cards/rules     adopted/retired             wiki pages (conclusions)
   retired ledger             records/next action         raw/ (L1 sources)
          │                                                 │
          ▼                                                 ▼
   Capability layer skills/<name>/SKILL.md ◄── per-skill junction ── client skills/
   (single real copy)

   Asset vault: asset-browser.html → _meta/catalog*.json → originals (hardlinks keep old paths)

   Support: git (local text rollback, no remote) | backups/hashes | guard scripts (read-only)
```

In one line: **the entry is a pointer, the source is one copy, current state lives on the project home, history lives in the archive, checks live in read-only scripts.**

---

## 2. Principles: Why This Holds Together

### P1　Context is scarce: externalize durable experience, put only pointers at the entry

- **Disease**: every new session starts exploring from zero; stuffing the whole journey into one huge file blows the context and makes readers miss half of it.
- **Reason**: model context is guaranteed only within one session — **not across sessions or clients**. Only files on disk survive. But you cannot read all files: progressive disclosure — the entry carries only "where to go" metadata; load full text on demand.
- **Implementation**: `MEMORY.md` holds one or two pointer lines; shared `INDEX.md` maps "what I want to do" to a capability card; details live in skill bodies, wiki pages, project homes; daily logs and archives stay out of the default read path.
- **Anti-pattern**: copying evidence and five workflows into the entry; treating last chat's transcript as this session's evidence.

### P2　Layer by "who reads it, in what situation", not by topic or software

- **Disease**: merging everything into one giant store, or splitting by music/video/writing; assets with different lifecycles and write rules mix, and one edit hurts everything.
- **Reason**: **read frequency, authority, and mutability** are orthogonal. Hot entry fits pointers; conclusion layers hold citable stable facts; the knowledge base is an **optional, human-facing project retrospective archive** (low frequency, not in the default read path); the asset vault holds binary originals; the project site holds current state and trade-offs. Mixing layers means governing with the wrong rules.
- **Implementation** (by usage, not topic):

| Layer | Contents | Fact authority | Who edits | Where to look |
| :--- | :--- | :--- | :--- | :--- |
| Entry / routing | Pointers and task map | no facts | rarely | auto-injected `MEMORY.md`, `INDEX.md` |
| Capability (skill) | Repeatable methods, criteria, bans | must state evidence | gated | `skills/<name>/SKILL.md` |
| Conclusion layer | Short claims + `CL:` ID + date | citable, check `asof` | with expiry | domain `结论层/*.md` |
| Knowledge base (optional) | Project retrospective archive: summaries/entities/concepts/analysis | each claim traceable to raw | organised after a retrospective or explicit topic | `wiki/` → `raw/` (L1) |
| Asset vault | images/audio/video originals | content identified by hash | add / save-new only | vault path + browser |
| Project site | current version, adopted table, retired branches | status authority | after delivery | `<project>/_project.md` |

- **Anti-pattern**: forcing frequently read operation rules into wiki concept pages; writing project status into a skill; mixing assets under topic folders without a canonical copy.

### P3　Single source: one real body, everything else is a link

- **Disease**: one skill copied in three client folders; old copies left around; editing one misses two; an Agent reads an old gate and the whole report goes the wrong way.
- **Reason**: **copies always diverge**, no matter how disciplined people are. A Windows directory junction makes several paths point to **the same physical directory**: edit anywhere, all see it; read anywhere, it is the source. A pointer line has the same property — it has no second body to drift.
- **Implementation**: exactly one real `skills/<name>/`; other clients' `skills/<name>` are junctions to it; index/capability cards state the source; memory entries are one-line pointers; any second body is either turned into a link or physically removed and recorded as abolished.
- **Anti-pattern**: citing `.bak`, old versions, or pre-fold snapshots; leaving abolished text in place with a "deprecated" label (registering abolition ≠ executing it).

### P4　Single owner: a unique copy is not the same as a unique owner

- **Disease**: two skills each have one copy, no redundancy, yet give opposite instructions for the same subject; each looks fine alone, together they collide.
- **Reason**: each judgement needs exactly one home. Otherwise nobody knows which side to edit and conflicts cannot be adjudicated.
- **Implementation**: an owner table assigns each class of judgement to one carrier; others may only point to it, never restate the conclusion; check the owner before writing; duplicates lose one copy and gain one reference.

### P5　Experience needs confidence and expiry, or reuse becomes dogma

- **Disease**: a one-off parameter becomes an "iron law"; community lore becomes "official"; a local README becomes "upstream source"; different preconditions misjudged as conflicts. Experience gets more wrong the more it is reused.
- **Reason**: experience is not a natural constant. It depends on version, machine, task and sample size; without those labels a reader cannot tell whether it still applies. Knowledge needs explicit evidence tiers and expiry so it can be downgraded or withdrawn.
- **Implementation**:
  - Evidence tiers: A1 (official online text / verbatim snapshot) > A2 (official contract) > A3 (authoritative tutorial) > B1 (local source/README) > B2 (local test) > C (community/inference). B1 proves what is installed here, not what upstream is.
  - Instruction strength: P1 long-term rule / P2 verifiable criterion / P3 one-off parameter; P3 must say "this task only" and is never promoted to a ban.
  - Conclusion four fields: `asof`, criterion (test / source / inference), verification, expiry. Missing one → downgrade to lead first.
  - Conflicts: first check units, task, and target/chain; different conditions mean a boundary, not a conflict. True conflicts keep both sides and are registered.
- **Anti-pattern**: writing "do not use X" without tier or condition.

### P6　Repeal and rollback: old knowledge must leave the read path physically

- **Disease**: old conclusions still on disk and still read; bad edits cannot be undone; hoarding versions "for traceability" creates noise.
- **Reason**: any text in the read path competes for attention — **strikethrough, moving to the bottom, or same-folder archiving is not removal**. And edits go wrong: keep old text in an archive/backup, version text files, send deletes to the recycle bin. Separate "traceable" from "read by default": history is findable, not loaded.
- **Implementation**: one current conclusion per topic; old full text (with four fields, replacement, reason) moves to `已废止.md`, leaving one pointer line; obsolete skills leave the read path with a backup; wiki/rules under local git (no remote); backup/snapshot before rewrites; deletion starts from a manifest (path, size, reason, reference risk, SHA-256) and goes to the recycle bin.
- **Anti-pattern**: "strike it out but leave the old text in the body"; keeping backups inside the default search path.

### P7　Externalize current state at the entry — not in memory, mtime, or folder names

- **Disease**: versions look identical and mtime guesses wrong; one song has several names across drives; folder names differ by one character; a new session does not know what was adopted.
- **Reason**: filesystem time is not a human adoption decision; adoption is a decision and must be written down. **State is at the entry; history is evidence.**
- **Implementation**: `_project.md` records adopted version, current deliverable, first next action, adopted table, retired branches (with conditions to reopen), key trade-offs; alias table unifies names; assets carry metadata (title, tags, aliases, SHA-256); delivery updates the home and records.
- **Anti-pattern**: "latest version is in that folder"; sorting by mtime to pick the current version; retired branches only mentioned in chat.

### P8　Mechanical gates + reversible operations + low-friction upkeep

- **Disease**: broken links, orphans, counts, line endings, prohibition wording, timeline overruns — eyeballing always misses; rules pile up, cost injection budget, and annoy the user.
- **Reason**: **structural checks go to read-only scripts; semantic judgement stays with humans/models**. Test the tool on a real failure first; if precision is low, report only, never block. Compute counts instead of handwriting them. One table beats three duplicated workflows. Keep only sentences that change action; move rationale to design docs.
- **Implementation**: read-only guards return 0/1/2 (pass / failures / tool error): `wiki_health.py` (structure, links, orphans, counts), `guard.py lint/freshness/index` (rule rot, stale `asof`, computed counts), `verify_timeline.py` (timeline gates), `check_abc.py` (score before generation), `check_render.py` (sung characters after generation), `env_probe.py` (probe before claiming a tool is absent); run self-check and tests after edits.
- **Anti-pattern**: eight rituals for a three-minute edit; making every check blocking so false positives train people to ignore all warnings; keeping dead or contradictory clauses in rule files.

---

## 3. Technical Path: How It Lands on Disk

### 3.1 File protocol: Markdown + metadata + links

| Element | Convention | Why |
| :--- | :--- | :--- |
| Sources | Plain UTF-8 Markdown / JSON / CSV; binaries keep extensions | Readable, diffable, migratable, not locked into a database |
| Frontmatter | YAML: `tags`, `aliases`, optional dates/status/source | Obsidian-compatible; `aliases` make old names searchable |
| Links | Relative paths or `[[wikilinks]]` inside a vault; cross-drive must be absolute | Relative paths fail across drives (hit in practice) |
| IDs | Conclusions `CL:<group>-<n>`; assets SHA-256; dated report filenames | Stable references survive renames |
| Immutability | `raw/` files never renamed or edited after intake; deletes only to recycle bin | Source traceability; operations reversible |

### 3.2 Entry and routing: a pointer chain

Clients **hard-code** the auto-injected user/project `MEMORY.md`; keep it as a short pointer instead of moving it:

```markdown
## Shared entry (read-only pointers)
- Complex tasks & shared conventions: `<SHARED_ROOT>/INDEX.md`
- Resuming a project: `<PROJECT_ROOT>/_project.md`
- Domain experience: `<MEMORY_DOMAINS_INDEX>`
```

- Every hop answers only "where to go", never carries detail — keeps the entry small.
- `AGENTS.md` sits at the content vault root; models do not auto-read it, so the entry pointer must explicitly say "open AGENTS.md only for vault queries / intake / health checks".
- Onboarding a new Agent = write those lines into its user-level entry; touch no project content.

### 3.3 Capability layer: one body, joined skill by skill

```powershell
# Example: attach shared sources to one client (dry-run first)
.\tools\link-skills.ps1 -Source <shared-skills-root> -Target <client-skills-root> -DryRun

# Create one directory junction per skill
mklink /J "<client-skills>\<name>" "<shared-skills>\<name>"

# Remove: deletes the junction only, never recursive contents
rmdir "<client-skills>\<name>"
```

- **Never junction the whole folder**: it hides every native skill not present in shared. Join per skill; scan the target for existing different folders first, keep conflicts and report them — never overwrite.
- **Verify through the link**: read a file and write a temp file via the target path, read back via the source path; seeing a folder in `dir` is not enough.
- True-source order: index/capability card → non-empty file really exists → mtime/digest → who references whom. **Never judge by folder name** (an empty shell was once mistaken for current).
- On other platforms use symlinks or config paths; the principle is identical: one physical source, many access paths.

### 3.4 Memory and conclusion layer: small hot entry, stable IDs, concurrency protocol

Domain memory layout (example):

```
<domain-workspace>/.workbuddy/memory/
├── MEMORY.md            # hot entry: pointers + a few must-hit lines
├── INDEX.md             # domain index
├── 结论层/               # citable conclusions, one ID each
│   ├── A-cost-perf-hardware.md
│   ├── B-prompt-contract.md
│   └── 并发写协议.md
├── daily/               # process log (append-only)
├── archive/             # old versions, old authorizations, verbatim archives
├── writers.lock         # multi-session write lock (optional; idle when single)
└── tools/               # read-only retrieval/dedup/metrics helpers
```

A conclusion entry looks like:

```markdown
<details>
<summary><b>CL:B-12 Re-benchmark speed and VRAM on the same machine</b></summary>

> Stable ID: `CL:B-12`  asof 2026-12-10  [evidence:local test|status:active|asof:2026-12-10]

One or two sentences. Expiry: re-test after changing quantization level or driver.
</details>
```

- **Writing**: one writer per domain at a time (`writers.lock`); record mtime+size before reading, re-stat before writing, if changed re-read and merge; write via temp file + atomic replace; TTL 5 min; expired takeover logs `TAKEOVER`; `daily/` segmented per session and append-only.
- **Reading**: check `asof`, evidence, expiry; when expiry holds, cite the L1/L2 source and say it expired; old versions in `archive/` are never current evidence.
- **Tools**: retrieval/dedup/metrics scripts are read-only; plugins may enhance but **are never a prerequisite** (a gate once looked configured yet returned zero mounted entries at runtime).
- **Permissions**: old authorizations do not auto-renew; a one-time consent never becomes a permanent rule; user-level memory holds long-term preferences and pointers only.

### 3.5 Knowledge-base pipeline (optional): a project retrospective archive

**The trigger is an event, not a daily duty**: start only when a project ends and you decide to write a proper retrospective. During normal work, fix the skill, conclusion layer or project record directly; without a retrospective there is no need to build or maintain this vault. After the retrospective, feed reusable conclusions back into skills or the conclusion layer; the knowledge base itself stays for later source checks and organised pages.

Layout (the rule file is the sole authority; see [Practical Guide](../GUIDE.md)):

```
AGENTS.md
原始资料 raw/{已摄入/, 附件 assets/, [archive subfolders for bulk official docs]}
知识库 wiki/{目录 index.md, 日志 log.md, 综述 overview.md, 资料摘要 sources/, 实体 entities/, 概念 concepts/, 分析 analyses/}
报告 reports/
```

Minimal intake flow:

1. Judge authority tier (L1 raw / L2 conclusion layer / L3 process / L4 session log; only L1 and L2 are citable fact sources).
2. Read; write a summary page in `资料摘要 sources/`, named after the source title, no numbering prefix.
3. Update existing entity/concept/analysis pages; if unsure whether a new page is warranted, skip it and record in the report.
4. Check every claim against the source; mark inference as "non-source"; include `CL:` ID and `asof` when citing conclusions.
5. Conflicts keep both sides and go to the overview's conflict list — never resolved unilaterally.
6. Update overview (if global) and index; self-check three items: file locations / claim-by-claim source check / unresolved links.
7. Write a report and a log entry; **only last**, move the source into `raw/已摄入/` (unreadable files stay put and are listed).

Versioning and health:

- Local git history for the vault; `.gitignore` excludes Obsidian state, caches, temp files; no remote.
- `wiki_health.py` checks folder layout and whether handwritten counts match disk; broken links, orphan pages, undated state claims are standard audit items.
- Superseded conclusions move in full to `已废止.md` with reason and replacement; body keeps one pointer line.
- State claims carry dates; counts are computed when possible.

### 3.6 Asset vault: Chinese names, one canonical copy, hashes and hardlinks

Example layout (`<ASSETS_ROOT>` is your own asset drive location):

```
<ASSETS_ROOT>/_Library/
├── 00-Inbox/                    # new assets land here first, register then classify
├── Characters/  Scenes/  Props/  Poses/  Video/  Audio/
└── _meta/
    ├── catalog.js               # data loaded by the offline browser
    ├── catalog_meta.json        # human-editable metadata
    ├── cache.json               # incremental scan cache
    └── thumbs/                  # WebP thumbnail cache
```

Core fields per record in `catalog_meta.json` (matching the repo demo):

```json
{
  "rel": "Characters/DemoHero/HeroA-StageOutfit-Turnaround.png",
  "title": "HeroA - Stage Outfit Turnaround (character sheet demo)",
  "tags": ["DemoProject", "Character", "Turnaround"],
  "aliases": ["01_Hero_sheet.png", "Shot1 Pic1"],
  "project": "2026-Sample-Short",
  "sha256": "9d7e32b6…",
  "legacy_rel": "00-Inbox/old-location.png"
}
```

What `refresh_catalog.py` actually does:

1. Scans fixed category folders (`Characters/`, `Scenes/`, `Props/`, `Poses/`, `Video/`, `Audio/`, `00-Inbox/`), skipping symlinks/junctions.
2. Incremental cache keyed by `(path, size, mtime_ns, device, inode)` in `_meta/cache.json`: unchanged files are not rehashed or decoded; `--verify` rehashes all originals; `--rebuild` rebuilds all previews.
3. When a registered asset moves, it finds the old registration by SHA-256 and reports `Confirm move`; **the script never moves, renames, or deletes files** — naming conventions rely on people.
4. If a path had a registered SHA-256 and content changed, it reports `Content changed` and **hides the item** — the "save a new version, never overwrite" check.
5. Different paths with the same SHA-256 merge into one row and are listed for review (no auto-dedup).
6. `legacy_rel` records a historic hardlink path: if the old path is no longer the same file (`samefile` false), it reports `Hard link changed`.
7. Thumbnails go to `_meta/thumbs/<sha-prefix>.webp` (within ~740×560; Pillow/WebP for images, FFmpeg fallback); WAV via stdlib; other media need `ffmpeg`/`ffprobe`.
8. Outputs `_meta/catalog.js` (`window.ASSETS={rows, issues}`) and `_meta/cache.json`; issues contain type + relative path + hint, never absolute machine paths. Exit code 2 when review items exist, 0 otherwise.
9. `review_duplicates.py` is another read-only helper: size-first grouping, then byte comparison/hash grouping for equal-size files, identifying hardlink aliases and same-name/same-size candidates; prints to stdout for human review; changes and deletes nothing.

Why hardlinks and hashes:

- **Same-volume hardlinks**: old and new project paths share one disk copy, old projects still open, no double storage; read-only attributes affect every hardlink, so read-only is not used as protection; "save new version + SHA-256 change detection" catches in-place edits.
- **Cross-drive**: verify the canonical copy (same hash) before migrating and switching references; never keep two "canonical" copies on two drives.
- **Deletion**: manifest first (path, size, reason, SHA-256, reference risk); recycle bin only, never `del`; any reference risk stays for a human decision.

Offline browser (`asset-browser-demo/asset-browser.html`): a single HTML file opened via `file://`; reads `_meta/catalog.js` generated from metadata and scans; search by Chinese name/title/tags/old filenames, thumbnail grid, `#` anchors for linkable views; no backend, no upload.

### 3.7 Guardrails: read-only scripts outside content vaults, reporting by exit code

| Script | Question it answers | Key checks |
| :--- | :--- | :--- |
| `wiki_health.py` | Is the vault structure rotten? | page structure, folder consistency, handwritten vs disk counts |
| `guard.py lint` | Are rules rotting? | case leakage, unconditional bans, cross-carrier duplication |
| `guard.py freshness` | Is `asof` stale? | dates in body text, not file mtime |
| `guard.py index` | Are counts right? | computes skills / junctions / pages / bytes |
| `verify_timeline.py` | Is a timeline deliverable? | G1 span, G2 monotonic non-overlap, G3 long lines, G4 per-line onset alignment |
| `env_probe.py` + `tools_registry.json` | Is a tool present here? | `list/cap/bin/pkg/find/deep`; `deep` required before claiming "absent" |
| `check_abc.py` | Is the score legal? | structure before generation; `--lyrics` word count; `--json` for machines |
| `check_render.py` | How many characters were sung, at what second? | demucs + whisper re-listen (needs a Python with torch) |

Shared conventions: **read-only**; exit codes `0` all pass / `1` failures / `2` tool error; collect evidence before edits; test the tool itself on a typical fault (`--selftest`); low-precision rules report only, never block.

### 3.8 The full data flow of one task

Take "resume a video project" (generic skeleton):

1. A **new session** auto-reads only the one-line entry; opens the shared `INDEX.md` or the project home `_project.md`.
2. **Project home**: adopted version, first next action, adopted table, retired branches; check the alias table for nicknames; never guess by mtime.
3. **Capability card → skill source**: open the right `skills/<name>/SKILL.md`, read the current body; for any cited `CL:` conclusion, check `asof` and expiry.
4. **Work**: look up assets in the browser (name/alias → canonical path), follow the skill; one-off parameters stay L3 and never go into rules.
5. **Acceptance**: text/param checks → automatic metrics (timeline, render specs, hashes) → watch the cut; record each layer separately, never treat "automated pass" as "content correct".
6. **Land outputs**: final in `30-deliverables/`; versions and trade-offs in `15-records/`; assets into the vault and refresh; **update `_project.md`** adopted table and open questions.
7. **Distill**: only experience that will be reused graduates — into a skill (evidence + conditions) or the conclusion layer (four fields); organise into the knowledge base only when writing a formal post-project retrospective; expired text moves to `已废止.md`.
8. **Wrap up**: run guards, write log/report, keep pre-edit backups.

**Where does "what we just learned" go?**

| Kind of experience | Destination | Example |
| :--- | :--- | :--- |
| Navigation every session needs | entry / router | add a project-home path |
| Repeatable method, criterion, ban | skill body | "check timeline span before rendering" |
| Short citable fact | conclusion layer (`CL:` + four fields) | "this quantization tier drops speed at this VRAM" |
| Source-checkable research / project retrospective | wiki (optional, at post-project retrospective) | official doc summaries, project retrospective and cross-references |
| What was adopted / rejected | project site | adopted table, retired branches |
| One-off params and trials | project `15-records/` or `daily/` | this seed, this sampling command |
| Reusable binary assets | asset vault | final character sheet, empty plate, reference clip |

---

## 4. Boundaries: What It Does Not Solve

- **Not automatic memory**: the model can still fail to read or misread. Gates check what was written, not semantic truth.
- **Not transactions or sync**: the concurrency protocol turns silent overwrites into detectable conflicts, not automatic semantic merges; concurrent edits across machines are out of scope.
- **Does not stay correct by itself**: rules rot, conclusions expire, skills fork — audits, pruning and guards are upkeep you must schedule.
- **Needs restraint**: more entry text and rules means more tokens; tiny tasks should not run the full ritual; one-off requests should not self-promote into rules.
- **Not a team product**: built for a solo creator with multiple local Agents; collaboration needs separate permissions and review conventions.

---

## 5. Minimal Adoption Path (Nothing Has to Be Built at Once)

| Stage | Do only this | Done when |
| :--- | :--- | :--- |
| 0 · Entry | Write one line in the auto-injected `MEMORY.md`: where the shared index / project home is | A new session can follow the line to the project home |
| 1 · Project site | Add `_project.md` to one active project (goal, adopted version, next action, retired branches) | Next session resumes without reading chat logs |
| 2 · Single capability | Pick your most-used skill as source; junction/link it to other clients | Editing source updates all clients; old copies abolished and removed |
| 3 · Conclusion layer | Write three frequently used experiences with `CL:`, `asof`, evidence, expiry | Anyone citing them can see date and expiry |
| 4 · Knowledge base (optional) | **Build raw/wiki/reports only when a project ends with a formal retrospective**; audit once after organising it; skip if no retrospective | broken links 0, orphans 0, source gaps stated; reusable conclusions fed back into skills/conclusion layer |
| 5 · Asset vault | Normalize the most duplicated assets: canonical copy + folder convention + metadata | Search finds the canonical copy; old references stay distinguishable |
| 6 · Guardrails | Wire one read-only checker (`wiki_health.py` or `guard.py`); report only at first | Structural problems surface automatically after each edit |

Run the most painful layer first; add the next only after it is stable and saves you time.

---

## 6. Further Reading

- [Origin & Evolution](./HISTORY.md): which incident grew each principle
- [Practical Guide](../GUIDE.md): five workspaces, knowledge hygiene, and current rules
- [Lessons Learned](../LESSONS.md): seven deep case studies (including "顺路")
- [Knowledge Base](./KNOWLEDGE_BASE.md) · [Bootstrap Prompt](../BOOTSTRAP_PROMPT.md)
- Runnable examples: `tools/asset-browser-demo/`, `tools/init_library.py`, `tools/review_duplicates.py`, `tools/link-skills.ps1`, `tools/link-skills.sh`