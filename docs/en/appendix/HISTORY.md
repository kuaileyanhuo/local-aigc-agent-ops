# Origin and Evolution: From a Local Memory Store to This Framework

[中文版](../../zh/appendix/HISTORY.md) | [Back to README](../../../README.en.md) | [Practical Guide](../GUIDE.md) · [Lessons Learned](../LESSONS.md)

> This was not designed on a whiteboard first. Starting from the day the first local knowledge-base folder was created (2026-10-06), almost every rule here came from a real failure, rework, or misjudgement: **hit the wall first, patch the hole, then write the patch down as a criterion**.
> Below is the timeline: what broke, why the old approach failed, what replaced it, and which principle survived. Dates and counts come from local reports (see "Scope and Sources" at the end); anything without a report is not written as fact.

---

## 0. Before the Knowledge Base: "the AI forgets when you open a new chat"

Before the knowledge base existed, the first system was a **session-memory architecture** (archived in "00 Memory System Design"). Two pains:

- the AI forgets everything when you switch chats;
- project folders leak facts into each other, producing wrong conclusions.

The first design split memory by **read frequency**: hot (boundaries, index, refined conclusions — must read at start), warm (full archives — recall on demand), cold (daily raw logs — append only), plus prefix/write/read isolation. It borrowed from Basic Memory (Markdown as the single source of truth, wikilinks), Talamus (provenance on every memory, corrections via review rather than overwrite), and Anthropic Agent Skills' progressive disclosure; it rejected cloud-first mem0 and heavy graph databases.

The seeds of everything later were already here: **hot zone holds pointers, not full text**; **every claim must trace back to its source**. But it only solved one Agent's memory over time. It did not solve:

- every Agent keeping its own copy;
- memories growing forever and one-off requests hardening into permanent rules;
- finished work scattered across drives — hard to find, easy to pick the wrong version;
- expired conclusions still cited as current truth.

---

## 1. 2026-10-06: Day one of the knowledge base exposed eight hard constraints

Following the LLM Wiki pattern, a local Obsidian vault was created: `原始资料 raw/` (read-only), `知识库 wiki/` (model-maintained), `报告 reports/`, plus `AGENTS.md` at the root. On the same day, **69 memory files (1,212,219 bytes)** from the user level and four workspaces were copied into raw with SHA-256 verified one by one; the first pass produced **30 content pages / 33 pages total**.

**Eight hard constraints hit on the very first day** (recorded in the analysis "Memory Migration and Knowledge-Base Integration"):

| # | What we hit | Why we could not force it | What we did |
| :--- | :--- | :--- | :--- |
| 1 | Clients **hard-code** memory paths and auto-inject workspace `.workbuddy/memory/MEMORY.md` | Move the file and the runtime no longer finds it | **Copy only**; leave originals untouched |
| 2 | The knowledge base forbids using working memory or old logs as fact sources | Dumping memory straight into wiki pages breaks the rule | Memory is raw material only; re-write into summary/entity/concept pages |
| 3 | `raw/` forbids subfolders, but 69 files repeat `MEMORY.md` ×4 and `INDEX.md` ×2 | Keeping names causes overwrites; renaming clashes with "raw files are never renamed" | Disambiguate before intake with `<workspace>__<subpath>__<filename>`; freeze names after intake |
| 4 | The rule says "one file = one source", which would create 69 highly redundant summaries | Too fine-grained to be useful | Aggregate into **4 source units** by workspace; flagged as an interpretive deviation |
| 5 | Memory is split by read frequency; wiki is split by content type | The two taxonomies are orthogonal | Keep them separate; no 1:1 mapping |
| 6 | Memory is append-only; wiki may delete claims with no source | Direct rule conflict | Memory originals never fall under wiki health checks; wiki only edits its own pages |
| 7 | Memory carries lots of status ("in progress / to do / pending") | Status is not durable knowledge | Wiki takes durable conclusions only; status stays in memory |
| 8 | **The AI does not automatically read `AGENTS.md` in the vault** | Rules nobody loads do not exist at runtime | Add a one-line "knowledge base entry" pointer to the auto-injected memory entry |

The first two health checks also found: 7 self-corrections inside the source material; two sources disagreed on a word-count figure (500k vs 700k) — kept **both, unresolved** per rule; a "max 8000" claim had no traceable source. The lesson: **separate source text from inference, never silently merge conflicts, never state unsourced numbers as fact.**

---

## 2. 2026-10-11: "Frozen for five days, the vault became an outdated answer source"

After 10-06 the vault stayed frozen for five days while domain conclusion layers grew rapidly (video domain built `A–G＋Z`; music domain built `R0–R8`). A coverage check found **26 key conclusions had zero coverage** in the vault (`Spark`, `DMAD`, `MMS_FA`, `结论层`, `CL:` all returned zero hits).

Left that way, the vault was an **outdated answer source**: not empty, but confidently stale. The user ordered a revival on 10-11, and four things changed:

1. Added **"incremental intake after memory spillover"**: when conclusion layers gain entries, gaps must be ingested with `CL:` IDs and `asof`.
2. Established **L1–L4 authority tiers**: L1 raw source (highest); L2 conclusion layer (citable with `CL:` + `asof`); L3 process layer (`daily/`, `archive/`, all `.bak` / old versions — leads only); L4 session logs (locating only).
3. Allowed **archive subdirectories under `raw/`** for bulk official docs (e.g. 32 package READMEs), originals only, never model-written notes.
4. Enabled **git versioning** to replace 46 timestamped snapshots on the raw/memory side, giving byte-level rollback; **no remote, no publishing**.

Lesson: **a knowledge base is a living vault, not a one-time archive; without updates it gives increasingly certain outdated answers.** Text sources deserve version control, but version control must not upload private material anywhere.

---

## 3. 2026-10-12 – 10-14: Concurrent writes, line endings, plugin dependency

Engineering problems that show up whenever a filesystem is used as a database:

- **12 files had mixed line endings** across 3 domains — scripts misread diffs; later rules required uniform endings and a snapshot before edits.
- User-level `MEMORY.md` had only **4.7 KB left**; the hot zone was nearly full. This forced hot-zone pointers with archives in warm/cold zones.
- Multiple sessions or sub-agents could write the same source file at once. The state was mtime check + atomic write + audit log: **no real transaction, no lock**. A **Concurrent Write Protocol** was added: one writer per domain at a time (`writers.lock`), compare-and-swap on mtime + size (if changed, re-read and merge), atomic write via temp file + rename, lock TTL 5 minutes, append-only `daily/` segmented by session, audit fields `mtime_before/after`.
- A memory-gate plugin was attempted, but on 2026-12-15 a recheck found `dsh-memory-gate` in config while a runtime query by package name returned zero entries — **no proof reminders, audits, or decay were actually running**. Bottom line: **file entries and rules must work without any plugin online.**

Lesson: **concurrency is not a matter of hoping the model checks mtime; it is a protocol that makes conflicts detectable.** **Never make persistence depend on one client plugin staying alive.**

---

## 4. 2026-10-29: One filename prefix caused 24 broken links + 19 orphan pages

By the third full audit the vault had 92 wiki pages and 106 source files. The biggest issue was not content but a **naming mismatch cascade**:

- A batch-intake script prefixed 19 summary filenames with `H3-` (some became `H3-H3`), while index links used titles without the prefix → **24 broken links, 19 orphan pages**.
- Two summary folders existed: the rule's `资料摘要 sources/` and a nested `资料摘要/sources/`.
- One filename lacked a space (`循环壁纸MV端到端.md` vs link `循环壁纸 MV 端到端`); one link pointed to a "to be created" page; two places kept old paths.
- The overview claimed "70 files / 34 pages" vs actual 106 files / 92 pages; index frontmatter said 86, body said 90, disk said 92 — **three conflicting numbers**.
- **19 summary pages sourced material outside `raw/`**, unverifiable inside the vault; source gaps were flagged and left for the user to decide.
- 47 state statements ("currently / now") had no timestamp; the 4 riskiest got dates and expiry notes; the rest were quotes and left alone.
- A failed shell redirection left a 0-byte placeholder at the root.

**Fixes and consequences**: restore source titles, merge nested folders, add a structural checker (later `wiki_health.py`), compute counts instead of typing them; **require timestamps on state assertions**; same day, add "Conclusion Validity" to `AGENTS.md`: four fields (`asof`, criterion, verification, expiry), superseded conclusions move **in full to `已废止.md`** with a one-line pointer left behind.

Lesson: **naming is the interface of the link system, not neatness for its own sake**; **anything machine-checkable (broken links, orphans, counts, source presence) should not rely on human eyes**; **conclusions must expire, or the vault accumulates "once-correct errors."**

---

## 5. 2026-11-01: Rules got bloated enough to cause aversion — time to subtract

User's words: "I kept everything for traceability, but now it feels overwhelming… **rules must not be this bloated.**"

`AGENTS.md` had several diseases:

- **Dead / conflicting clauses**: telling the AI to use Obsidian Web Clipper and Dataview while the user rule says "no Obsidian community plugins on this machine." Never executed, yet injected every turn.
- **Rationale crowding out actions**: two paragraphs explaining "why abolition reasons are mandatory" and "why moving to the bottom is not enough" cost ~900 B per injection and changed no action; moved to a report, one-line criterion kept.
- **The same workflow written three times**: single intake, batch intake, incremental intake shared 90% of steps; three copies cost ~2 KB per turn and contradicted each other. Merged into **one two-mode table**.
- **A stale gate registry**: `Tools/guards/` had 6 scripts, the table listed 3; the other 3 were added from each script's own docstring, not guesswork.

Lesson: **every injected rule has a token cost; more rules is not better**; **separate actions from rationale**; **one constraint appears in exactly one place**.

---

## 6. 2026-11-11 – 11-12: Shared conventions v1.0 — multi-client conflicts erupt

Triggered by the user: "**memory is messy, finding things takes ages**" and "**we all point to one folder, why do memory formats still differ?**" The 11-12 diagnosis turned the pain into three measurable classes: slow lookup, one song's files scattered, and agents unable to read each other's conclusions.

### 6.1 Multi-client memory: "shared folder" was an illusion

- Each Agent has two memory layers: **project-level** follows the project folder; **user-level** is hard-coded under its own install directory.
- Measured in the same project folder: qoder's project `MEMORY.md` was 2408 B (11-11 01:31), workbuddy's was 5927 B (11-09 05:47) — same name, same project, **different content and dates**.
- Three formats (qoder one lesson per file; workbuddy iron rules + symptom router; qwen persona/facts/diary) were each fine, but **mutually invisible**. Hard-merging loses structure, and each client keeps writing its own format, so it splits again.
- Solution: **unify only the L0 index layer; never merge L2 private memory content.** One shared hub; every client's user-level entry gets a one-line pointer to the shared index and project home. Cross-drive links must be absolute (relative `..\..\..\D\...` fails — hit on the first try).

### 6.2 Skill sources: duplicate copies, empty shells, opposite gates

| Measured problem | Evidence | Response |
| :--- | :--- | :--- |
| Judged current version by folder name — wrong | `.qoder-cn\skills\voice-convert\` was an **empty shell** (empty `scripts/`, 0 files, no SKILL.md); `.workbuddy\voice-convert-pipeline\SKILL.md` was newer and referenced by new `yue2-cover` | True-source order: index/capability card → does a real file exist → mtime/digest → who references whom |
| Old skill gate was the **exact opposite** of the new one | Old `yue2-lyric-swap-keep-melody` forced `score_vocal_octave(-1)` to drop the score an octave; new `yue2-cover` says the +12 semitones are a dialect convention, submit as-is. Reading the old one would turn the whole song into a male voice | Old skill removed from the read path on 11-16; `.bak` files are L3 and never evidence (9 found under `.workbuddy\skills`, 345,423 B total) |
| Whole-folder junctions would hide native skills | The original plan replaced each client's entire `skills\` folder with a junction to shared; before execution, native skill counts were **2 / 31 / 34** — plan cancelled | **Per-skill junctions**: 2026-11-11 record shows 27 shared skills, 61 junctions (native counts adjusted to 2 / 29 / 33 after stub/retired cleanup), 81/81 access checks passed, writes propagate; undo uses `rmdir` without `/s` |
| A second copy of an ability | Audit found a skill registered "abolished" in three places while the file stayed untouched | **One ability, one carrier**: one real copy + junctions or pointers only |

### 6.3 One-off requests hardened into iron laws; community lore as official policy

- **0.5 s/frame became an iron law**: on 2026-11-07, while judging whether an account was "sticker type or edit type", the user said in passing "at least look at ten videos, one frame every 0.5 s"; the record noted it as a user request. Days later it was written as "⛔ must extract frames (1 per 0.5 s, at least 10 videos)", and copied into a new skill on 11-11. Applying 0.5 s sampling to transition analysis found "0 hard cuts"; re-checking at 30 fps moved median frame difference from **32.68 → 4.17** (8× difference) — the original finding was an undersampling artifact. → **P1 principle / P2 criterion / P3 one-off parameter** (originally called L1–L3 in local notes); P3 must say "this task only", never promoted.
- **Community advice written as "official"**: "RVC officially requires +12 for male→female" was absent from official FAQ; retired to `已废止.md`.
- **Local files are not official sources**: a local `hyperframes-main/README.md` was used as A1 authority against an online article; the official GitHub listed a different skill count. A later recheck found that local clone no longer on disk, so the exact numbers cannot be cited; the rule stands. → **A1–C evidence tiers**: A1 official online text/verbatim snapshot, A2 official contract, A3 authoritative tutorial, B1 local source/README, B2 local test, C community/inference; B1 proves what is installed here, not what upstream is.
- **Different preconditions misread as conflict**: pitch shift `+7` vs `±12` seemed contradictory until the source showed `+7` holds when accompaniment is transposed too, `±12` when it is fixed. → **Three conflict checks**: units, task, target/chain; only if all three match and claims still oppose is it a true conflict.

### 6.4 Projects and assets: one song, three names, two drives; only 3 of 13 projects followed the template

- **Aliases and drive splits**: `2026-风飞过来` (C: 9.4G) / `我乘着风飞来` (D: 928M) / a render titled "追过来"; `诀别书 = 涟漪 = 昔涟` split a 85M source and a 15G project into two folders; identical source WAVs matched by MD5. `流萤` turned out to be a character/voice name, not a song title.
- **Structure drift**: only 3 of 13 projects fully followed the `00/10/20/30/90` template; two folders differed by one character (`40-字幕工程` vs `40_字幕工程`); identical subtitle files appeared across projects.
- **Stale map**: `_索引.md` was 521,962 B, 6,251 entries, generated 10-13, missing 5 folders and wildly outdated; D: had 34.2G of assets and no index. A `_待清理` folder sat at 3.7G for 27 days because nobody dared execute it.
- Response: **project home `_project.md` + alias table + shared capability cards**; navigation is project-centered, not one giant catalog; recycle bin and manifest-before-delete entered the conventions.

---

## 7. 2026-11-16: Single source is not enough — one owner per matter, plus guardrails

### 7.1 Two single-copy skills can still fight

The **"electro-music incident"**: `voice-convert-pipeline` §5 wrote "per-frame level rematch | tried it", contradicting `mix-master-chain` §1. Both skills had exactly one copy — no stale duplicate. The problem was **two owners for one matter**.

→ Created the Ownership Table (one owner each for voice conversion, mixing, subtitle visuals, visual system, image generation, H3 prompts, timeline editing), plus three skill-writing criteria:

1. one conclusion lives in exactly one carrier;
2. a prohibition must state the tier or condition;
3. the evidence column only allows A1/A2/A3/B1/B2/C — "tried it / tutorial didn't say / case" is not evidence.

### 7.2 Rule-layer guardrails: test the tool before it polices you

New read-only `Tools/guards/guard.py`: `lint` (cases leaking into read paths, prohibitions without conditions, duplicate phrases across skills), `freshness` (whether `asof` in text is stale, not mtime), `index` (compute counts instead of handwriting them).

The first lint rule was wrong: its qualifier list contained "见" ("see"), so the day's real bug (`| 逐帧电平回配 | 试过，见 §6 |`) passed. Only after pinning `--selftest` to that bug shape was it fixed. Measured precision was low (of 5 hits, ~1 true positive + 1 half); only the high-precision `ban_no_basis` became a blocker, everything else reports only. **A gate that lets the typical error through is no gate; a gate with too many false positives trains people to ignore alarms.**

---

## 8. December 2026: skill-writing gate, plugin retirement, asset sources

- **12-15 plugin assumption retired**: memory system rebuilt; old authorizations, schedules and pending items archived; re-confirmed "do not depend on the plugin being online." No default user-level rules; a one-time consent does not auto-renew.
- **12-18 skill-writing gate**: an unsourced "Compact 2–3 sentences" requirement on a Tela model page conflicted with the official MiniMax prompt skill. → every normative claim in a skill must carry its evidence tier; third-party/mirror docs are not automatically A1; conflicts must state which claim is dropped and what replaces it.
- **12-15 – 12-28 asset vault v2.0–v2.4**: human-searchable Chinese names; one canonical copy on D:; same-volume hardlinks keep old project paths alive; save new versions instead of overwriting; refresh detects SHA-256 changes and broken hardlinks; manifest before delete, recycle bin only. Read-only attributes affect every hardlink, so **read-only is not used as protection**. One scan of "叫我一声小鸟" found **831 duplicate candidates (~1.5 GiB logical)**, of which **402 were still referenced**, 374 had no explicit reference, 44 same-name to disambiguate, 11 protection rechecks — **none deleted**.
- **12-27 – 12-28 "顺路" 15 windows**: every automated check passed, yet watching the cut revealed a double-door frame at frame 2447, star-mirror drift, wrong hand landing; five cuts removed 207 frames; nine equal-size upscale variants led to choosing the M version at 1080p (slightly softer edges in exchange for stable grain). → acceptance in three layers (text/params → automatic metrics → watch the cut); separate actual observation / pre-emptive avoidance / post-hoc inference; keep trade-offs in project records. See the [production review](../../../examples/en/shunlu-15-window-production-review.md) and [Lessons Learned #07](../LESSONS.md#07-passing-automated-qa--good-final-video-15-window-short-film).

---

## 9. One-page look-back: what all these failures forced into existence

| Recurring disease | Root cause | Principle that grew | Mechanism |
| :--- | :--- | :--- | :--- |
| Every new chat / client starts from zero | Context is ephemeral; stable knowledge sits in one-off chats | **Externalize + progressive disclosure**: hot zone holds pointers | entry pointer, L0 index, project home |
| Fix one place, miss another; stale copies win | Copies always diverge | **Single source**: one body, everything else is a pointer or link | per-skill junction, capability card |
| Two conclusions fight | Unique copies without a unique owner | **Single owner** for each class of judgement | owner table, three criteria |
| One-off request becomes law / inference becomes official | No strength or evidence tier | **Experience carries confidence and expiry** | A1–C, P1–P3, four fields |
| Retired conclusions return | Old text still in the read path | **Physical retirement**: move full text out, leave one pointer | `DEPRECATED.md` (local name `已废止.md`), skill removal |
| Wrong version reopened; old branch retried | State kept in heads or folder mtimes | **Externalize state at the entry**: adopted + retired + hashes | `_project.md`, resume card, registry |
| Can't find assets; afraid to delete | Same file copied everywhere | **Single canonical copy + hardlinks + manifests** | vault, offline browser, review list |
| More rules, nobody follows them | Willpower instead of checks | **Mechanical gates + reversible ops + low-friction upkeep** | `Tools/guards`, read-only checks, recycle bin |
| Vault confidently answers stale | Build once and freeze; one filename typo breaks all links | **Living vault + versioning + traceable sources** | git, L1–L4, `wiki_health` |

---

## 10. Scope and sources

This document is compiled only from existing local records; no new inferential numbers were added:

- Knowledge base: `2026-10-06 摄入报告` / `2026-10-06 体检报告` / `2026-10-11 增量摄入报告` (incl. revival log) / `2026-10-12 记忆系统体检报告` / `2026-10-29 体检报告` / `2026-11-01 AGENTS规则精简报告` / `2026-11-12 资产真源清单与记忆机制诊断` / `2026-11-16 规则层门禁上线与首轮体检`
- Shared governance: `约定.md` (v1.0–v2.4 changelog and body), `业务归属与判据.md`, `已废止.md`
- Memory system: `00-记忆体系设计.md` (early archive), `结论层/MS1-插件工程与教训.md`, `并发写协议.md`
- Production & assets: `顺路_连戏与剪辑复核.md`, `试跑记录.md`, `重复素材待审清单.csv`

For verbatim verification, return to the original reports; this document does not replace their authority.