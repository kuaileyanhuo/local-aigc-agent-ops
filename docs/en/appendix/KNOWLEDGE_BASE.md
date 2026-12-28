# Local Knowledge Base (Optional): A Project Retrospective and Verifiable Reference Layer

[简体中文版](../../zh/appendix/KNOWLEDGE_BASE.md) | [Back to Home](../../../README.en.md) | [Origin & Evolution](./HISTORY.md) · [Practical Guide](../GUIDE.md)

> This is not a layer the AI must read every day, and it does not need continuous upkeep. It is for **people who do a proper retrospective when a project ends**: put raw sources, organised conclusions, conflicts and data gaps into `raw/`, `wiki/` and `reports/` so you can look them up later. Day-to-day "how to do it, where things stand, where the assets are" is handled by skills, the conclusion layer, project homes and the asset vault. **Without a formal retrospective there is nothing to ingest and nothing to maintain here.** You may browse it, but it is not a default entry point.

---

## 1. Three-Way Division

| Layer | What it holds | Typical carrier | Maintained by |
| :--- | :--- | :--- | :--- |
| **Private memory** | Recent tasks, preferences, working context | Each agent's `MEMORY.md` / session memory | Human + agent, changes often |
| **Shared skills + conclusion layer** | Daily methods, workflows, criteria | `skills/**/SKILL.md`, domain conclusion-layer items (`CL:` + `asof`) | Updated after human confirmation, with source path and conditions |
| **Local knowledge base (optional)** | Project retrospective archive, raw sources, reviewed pages, reports | `raw/`, `wiki/`, `reports/` | Started by a human only for a retrospective or explicit need; agent organises |

**When to use it:** only two triggers — ① a project has ended and you decide to write a proper retrospective; ② the user explicitly asks to query, ingest or audit. When you fix a problem during normal work, update the relevant skill, conclusion layer or project record directly. **After writing a retrospective, feed reusable conclusions back into skills or the conclusion layer.** It is not a dumping ground for every conversation, nor auto-filled after every project.

---

## 2. Directory Layout

```text
AGENTS.md                    # single rulebook for this vault (template: templates/wiki/)
raw/                         # user-selected source documents; read-only, final authority
├── ingested/                # moved here after ingestion
└── assets/                  # images etc. (read text first, view images separately)
wiki/                        # Markdown pages created/maintained by the agent
├── index.md                 # grouped list: page + one-line summary
├── log.md                   # append-only: ingestion / audit / recorded queries
├── overview.md              # domain synthesis and conflict register
├── sources/                 # one summary page per source
├── entities/
├── concepts/
└── analyses/                # comparisons, Q&A write-ups, online supplements (marked non-original)
reports/                     # ingestion reports, health-check reports
```

- No script/template/readme folders inside the vault; no model-written "instruction" files mixed in.
- Batch-imported originals may get an archive subfolder under `raw/` (originals only).
- Page filenames in your working language; when a well-known translated name exists, use `Translated Name Original Name`.

---

## 3. Source Layers (L1–L4)

| Layer | Where | Authority | Ingestion / citation |
| :--- | :--- | :--- | :--- |
| **L1 Raw source** | `raw/**` | **Highest**; final authority | Cite directly, with file and line numbers |
| **L2 Conclusion layer** | Current conclusion-layer files (`CL:<group>-<id>` + `asof`) | **Valid factual source** | Must cite `CL:` id + `asof` date and say it comes from the conclusion layer |
| **L3 Process layer** | Logs, archives, all `*.bak` / backups / old versions | Lead only | Verify against L1/L2 before citing |
| **L4 Session logs** | Memory entry, chat history | Locate only | Same as L3; cite L1/L2 |

Backups and old snapshots are explicitly excluded from L3's citable part. Check `asof` and expiry before citing; if expired, cite L1/L2 and say that it is out of date.

---

## 4. Page Conventions

- Write in one primary language per vault; start pages with YAML front-matter using `tags` and `aliases` (Obsidian-compatible).
- Only use the agreed tag set: `source-summary`, `entity/person`, `entity/org`, `entity/product`, `concept`, `analysis`, `overview`, `index`, `log`, `ingest-report`, `audit-report` (translate to your own language consistently). Ask before adding tags.
- Relative links; don't give a summary page the same filename as the raw source.
- **When to create a page:** a method, person, org or product that has its own section or is a main subject gets a page; something only mentioned or used as an example is written into the related page, not its own page.

---

## 5. Fact Discipline

1. Every fact and quotation must be findable in the source; anything not in the source — including your own inference — is marked as inference/non-original.
2. Prefer four fields per claim: `asof`, basis (measurement / source text / inference), verification (command or exact comparison point), expiry condition. Missing one → treat as a lead and verify against L1/L2.
3. **One live conclusion per topic.** When replaced, move the old text in full to `DEPRECATED.md` in the same folder (keeping the four fields, replacement, reason, anchor); the live page keeps only the retirement date, topic, anchor and current location.
4. **Do not resolve conflicts yourself.** If two claims with no expiry conditions contradict, keep both, label them, log them in the overview conflict register and wait for the human.
5. Working memory and old logs are never factual sources; re-check the original before citing them.

---

## 6. Ingestion Flow (Formal Retrospective or Explicit Topic Only)

Applies to: ① organising a retrospective after a project ends; ② explicit one-off or batch ingestion asked for by the user; ③ authorised incremental ingestion of a long-running research topic.

| Step | One-off | Batch / incremental |
| :--- | :--- | :--- |
| 1 Check authority | L1–L4 | Same |
| 2 Read | Read fully, discuss key points | Skip discussion, read directly |
| 3 Summary page | In `sources/` | Same |
| 4 Update related pages | Entity / concept / analysis pages; no new folders; if unsure, don't create a page | Same; note skipped ideas in the report |
| 5 Deduplicate & cite | Same `CL:` or claim exists → fill gaps only; cite `source: <domain> conclusion layer CL:<group>-<id> (asof YYYY-MM-DD)` | Same |
| 6 Conflicts | Keep both + label + log in conflict register | Same, plus report |
| 7 Overview & index | Update `overview.md` if global judgment changes; update `index.md` | Same |
| 8 Self-check | File locations, each statement vs source, unresolved links | Same |
| 9 Report | Say the result in chat | Write `reports/YYYY-MM-DD ingest-report.md` and append a line to `log.md` |
| 10 Move source | **Last step:** move into `raw/ingested/` only after self-check | Same; unreadable files stay put and go in the report |

Online search only within the authorised scope; supplementary findings go into `analyses/`, marked with source and "not in the original", never into other pages.

---

## 7. Querying

1. Read `index.md` to locate pages;
2. Read the page, then verify against the raw source;
3. Answer with citations (file/line or `CL:` + `asof`); note expired claims explicitly.
Only save a Q&A write-up into `analyses/` when the user asks to keep it.

---

## 8. Health Check

Run when asked or authorised. **Checks:** contradictions between pages; stale claims superseded by newer sources; orphan pages with no inbound links; important concepts mentioned without a page; missing cross-links; data gaps fillable by online search; pages that contradict sources or unmarked inference; links pointing to the wrong file.

**Authorised fixes:** broken/wrong links, missing cross-links, missing attributes, index/page mismatch → fix directly; content contradicts source → restore source wording or mark inference; stale claims → move old text into `DEPRECATED.md` and leave a pointer; orphan → add inbound link; missing concept page → create if it meets the standard; page conflict → follow the source, or keep both if sources disagree and log them; data gaps → online findings go to an analysis page only. Only touch pages inside `wiki/`; never edit raw sources or rule files. Afterwards write `reports/YYYY-MM-DD audit-report.md` and append a log line.

---

## 9. Why It Is Not a Daily Experience Library

- **Sources and inferences blur**: later nobody can tell which sentence has a source;
- **Process-layer pollution**: old conclusions in logs/backups get treated as current fact;
- **Maintenance collapses**: consistency and updates cannot be guaranteed if everything is ingested;
- **Memory is not knowledge**: personal preferences and temporary context belong to private memory; reusable methods belong to skills and the conclusion layer; only material worth reviewing, re-verifying and updating belongs in the retrospective archive.

**If you do not currently write formal retrospectives (you fix the skill or conclusion layer on the spot), you can skip building or maintaining this vault entirely.** That is not giving up halfway; it is using it on demand. When a project ends and you do want a proper review, create or extend the archive then.

In one line: **ingestion is choosing what a retrospective needs, not daily dumping.**

---

## 10. Minimal Setup

- First ask: is there a finished project worth a retrospective for yourself? If not, skip this whole section;
- Rules file: copy `templates/wiki/AGENTS.en.template.md` (or `AGENTS.template.md` for Chinese) to `<VAULT_ROOT>/AGENTS.md` and adapt;
- Page templates: `templates/wiki/PAGE_TEMPLATES.md` (source summary / entity / concept / analysis);
- Start only with the folder skeleton, `index.md`, `log.md`, `overview.md`; create a summary page only once the first source arrives — no empty pages in advance;
- After the retrospective: feed reusable conclusions back into skills or the conclusion layer, instead of leaving "how to do it next time" in a retrospective page for someone to read.