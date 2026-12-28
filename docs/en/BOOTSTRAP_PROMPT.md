# Bootstrap Prompt (Copy & Paste to Your Local Agent)

[简体中文](../zh/BOOTSTRAP_PROMPT.md) | [Back to Home](../../README.en.md) | [Practical Guide](./GUIDE.md)

Do not copy this repository's paths or full rule set verbatim. Paste the prompt below into your local AI agent (Claude Code, Codex, Cursor, WorkBuddy, Gemini Bridge, etc.) so it can inspect your machine read-only and tailor a minimal setup.

---

```text
Please read README.en.md, docs/en/GUIDE.md, and docs/en/LESSONS.md in this repository first (optionally read docs/en/appendix/ARCHITECTURE.md for the underlying principles, and only read docs/en/appendix/KNOWLEDGE_BASE.md if I ask for a formal retrospective archive).

I do not want to copy the author's folder names or every rule verbatim. Instead, help me adapt the core ideas—tiny entry pointers, single-source per-skill linking, A1–C evidence tiers, P1–P3 instruction strength, physical deprecation, _project.md handoff cards, and a single-master offline asset library—into a minimal setup that fits my machine and workflow.

Before creating or modifying any files, do two things:
1. Run a read-only check of my OS, disk layout, and installed AI agent clients / skills directories (do not modify any existing files).
2. Ask me at most 5 brief questions to confirm:
   - Which AI agent clients I use and whether I resume work across clients or days;
   - What kind of creative or multi-step work I do and which assets I reuse across projects;
   - Where I want my shared hub and asset pool to live;
   - Whether I prefer ultra-minimal rules or strict reproducibility, and whether I want the offline asset browser;
   - Which 1–2 active project folders I want to organize first.

After I answer, propose a minimal layout (directory tree, only the rules I need, and 1-line entry pointers) and wait for my confirmation before creating anything.

Hard constraints:
- Never automatically delete, overwrite, or move my existing project files;
- Never promote a one-off preference from this chat into a permanent standing rule (keep P3 as P3);
- Show exact commands and undo steps before creating any symlinks, junctions, or hard links;
- Build only the skeleton and templates—never pre-fill empty pages or invent unverified facts.
```
