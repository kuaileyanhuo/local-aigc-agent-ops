# AGENTS.md — Local Knowledge Base Rules (Template)

> Copy to `<VAULT_ROOT>/AGENTS.md` and trim to your domain and habits. Rules are guardrails, not a cage: keep only what prevents the old mistakes from returning.
> 中文版： [`AGENTS.template.md`](./AGENTS.template.md)

## 1. What This Is

A local knowledge base holds **sourced, verifiable, updatable** material and conclusions — not a chat log dump. Read-only by default; ingest, fix, log or report only when delegated.

## 2. Directory Layout

```text
AGENTS.md
raw/
├── ingested/
└── assets/
wiki/
├── index.md
├── log.md
├── overview.md
├── sources/
├── entities/
├── concepts/
└── analyses/
reports/
```

- Source summaries go to `sources/`, entity pages to `entities/`, concept pages to `concepts/`, analyses to `analyses/`. No new folders, no model-written "readme" files.
- `raw/` is read-only: never edit, rename or delete; the only allowed operation is moving fully ingested sources into `ingested/`.
- Use `Translated Name Original Name` when a well-known translated name exists; never reuse a raw source's filename for a wiki page.

## 3. Source Layers

| Layer | Where | Authority | Action |
| :--- | :--- | :--- | :--- |
| L1 Raw | `raw/**` | Highest, final | Cite file + line |
| L2 Conclusion layer | live `conclusions/*.md` (`CL:` + `asof`) | Valid source | Always cite `CL:` id + `asof` |
| L3 Process | logs, archives, backups, old versions | Lead only | Verify at L1/L2 first |
| L4 Session | memory entry, chat history | Locate only | Same as L3 |

## 4. Fact Discipline

- Every fact and quote must be findable in the source; inference and synthesis are marked non-original.
- Four fields per conclusion: `asof`, basis (measured / source text / inferred), verification, expiry condition. Missing one → lead only.
- One live conclusion per topic; a superseded conclusion moves **in full** to `DEPRECATED.md` in the same folder, leaving only the retirement date, topic, anchor and current location.
- A conflict with no expiry conditions on either side: keep both, label, log in the `overview.md` conflict register and wait for the human.
- Working memory and old logs are never factual sources.

## 5. When to Create a Page

A method, person, org or product with its own section or treated as a main subject gets a page; something only mentioned or used as an example is written into the related page. Use only the agreed tag set; ask before adding tags.

## 6. Flows

- **Ingest:** authority check → read (discuss first if one-off; read directly if batch) → summary page → update related pages → dedupe and cite `CL:` + `asof` → handle conflicts → update overview and index → self-check → report/log → **last**, move into `ingested/`.
- **Query:** index first → read page → verify against raw → answer with sources; save to `analyses/` only when asked.
- **Audit:** find contradictions, stale claims, orphans, missing concept pages, missing links, data gaps, source mismatches, wrong links. Authorised fixes touch `wiki/` pages only; stale conclusions move in full to `DEPRECATED.md`; source conflicts keep both and go into the conflict register; online supplements go only to `analyses/` marked with source and "non-original"; write the audit report and a log line when done.

## 7. What You Can Trim

- Personal notes only: drop online data-gap filling and the detailed tag list first.
- Shared by a team: keep source layers, the four fields, deprecation and conflict rules.