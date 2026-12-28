# Lessons Learned: The Real Failures Behind Every Guardrail

[简体中文](../zh/LESSONS.md) | [Back to Home](../../README.en.md) | [Practical Guide](./GUIDE.md)

> None of these guardrails were designed on a whiteboard. Every one was added after a real failure, wasted render, or near-miss in long-chain AI song covers, multi-window AI video, and cross-session production. Private paths and credentials are removed; each case follows **What happened → Root cause → Fix**.

---

## 01. A Casual One-Off Request Became a Permanent Iron Law

**What happened**  
While classifying short-video accounts (checking whether an account used static stickers or video cuts), I casually told an agent: "Check at least 10 videos, 1 frame every 0.5 seconds." The note only recorded "user request." A few days later, another agent organizing skills rewrote it into a global rule: `⛔ MUST sample 1 frame every 0.5s (min 10 videos)`.  
When a later session ran **transition / hard-cut analysis**, it blindly applied 0.5s sampling and reported "0 hard cuts detected." Re-checking at 30fps showed an 8× difference in median frame delta—the original result was pure undersampling.

**Root cause**  
LLMs naturally generalize a single-scenario instruction into a universal law; adding "MUST / NEVER" looks rigorous while silently stripping away the original precondition.

**Fix: Instruction Strength (P1 / P2 / P3)**
- **P1 Long-Term Rule**: reserved strictly for standing rules explicitly confirmed by the user; approving once ≠ standing approval.
- **P2 Verifiable Criterion**: measured thresholds must carry a verification method, date (`asof`), and expiry condition.
- **P3 One-Off Parameter**: must be tagged "for this task only" with its scope; never promote to a global iron law. Derive sampling rates and batch sizes from what you are measuring, not from memorized magic numbers.

---

## 02. Marked "Deprecated" ≠ Retired: Stale Files in Scan Paths Still Get Loaded

**What happened**  
A skills audit uncovered an early song-cover skill marked "deprecated" in **3 separate documents**, yet its `SKILL.md` still sat untouched inside the active auto-scan directory. Its `score_vocal_octave(-1)` rule directly contradicted the new pipeline and risked shifting an entire vocal render down an octave if auto-loaded by a new session.

**Root cause**  
Humans skip text labeled "deprecated." Agents that auto-discover skill folders or search workspace files still load any text remaining in the active read path and let it influence decisions.

**Fix: Physical Deprecation**
- **Move retired skills physically out** of active `skills/` directories into archive backups.
- **Move superseded conclusions in full** into a standalone `DEPRECATED.md` (keeping original date, basis, and replacement), leaving only a one-line pointer at the original spot—never strikethrough copies or bottom-appended updates.

---

## 03. Whole-Folder Symlinks Nearly Hid Dozens of Native Skills

**What happened**  
Working across three AI agent clients, I first planned to replace each client's entire `skills/` directory with a junction to a shared folder. Checking before executing revealed **2 / 31 / 34 built-in native skills** living inside those directories—replacing the whole folder would have hidden them all. The plan was cancelled on the spot and never executed.  
The check also caught two subtle hazards: one candidate folder was an **empty shell** (only an empty `scripts/` subfolder, 0 files), and running `rmdir /s` on a Windows junction risks recursively deleting the shared source.

**Root cause**  
Treating a client's `skills/` directory as empty user space ignores vendor-bundled capabilities and assumes directory names guarantee valid contents.

**Fix: Per-Skill Linking + Existence Checks**
- Link individual skills via [tools/link-skills.ps1](../../tools/link-skills.ps1) (Windows) or [tools/link-skills.sh](../../tools/link-skills.sh) (macOS/Linux) so shared skills coexist with native client skills.
- Editing the canonical copy updates every client immediately with zero manual syncing; existing non-matching same-name folders are preserved and reported as `[Conflict]`.
- Unlinking deletes only the link itself (never recursive deletion). Always verify `SKILL.md` actually exists before trusting a folder.

---

## 04. Community Folklore and Stale Local READMEs Presented as "Official Rules"

**What happened**  
Three variants of the same bug hit in quick succession:
1. Memory recorded "official RVC rule: shift +12 semitones for male-to-female"—checking the official FAQ found no such rule; it was pure community folklore dressed up as official policy.
2. When verifying an open-source tool's feature count against an online article, an agent cited an outdated local README clone to contradict live GitHub documentation.
3. A third-party runner's shorthand prompt guide conflicted with the model vendor's official prompt spec and was silently copied into a skill.

**Root cause**  
Agents implicitly trust whatever text they just read from local disk and rarely question whether a local copy is stale, mirrored, or unofficial.

**Fix: Evidence Tiers (A1–C) & "Local File ≠ Official"**
- **A1 Live official docs** (or dated verbatim snapshots with URLs) define what a tool is and what official policy says.
- **B1 Local source / README** proves only what is installed on this machine—it can never override upstream official docs.
- **C Community tips / inferences** are welcome as starting clues, but must be labeled "non-official / empirical" and never written as official rules.

---

## 05. Different Preconditions Misdiagnosed as "Contradictory Docs"

**What happened**  
While organizing audio and pacing specs, two docs listed different pitch-shift values (`+7` vs. `±12`) and different tempo metrics (`chars/sec` vs. `words/sec` and onset rate). Seeing mismatched numbers, an agent flagged them as a "knowledge conflict" and nearly retired a valid rule.

**Root cause**  
Source inspection confirmed that `+7` applies when accompaniment is transposed along with vocals, while `±12` applies when accompaniment stays fixed; and `chars/sec` vs. `words/sec` aren't even the same unit. Different numbers side by side ≠ contradiction.

**Fix: Three-Check Conflict Rule**  
Before declaring two docs contradictory, verify in order: **Same unit? → Same task/decision? → Same target/pipeline?** Only opposite instructions under all three identical conditions count as a real conflict. When only conditions differ, document the applicability boundary instead of deleting one side.

---

## 06. 402 of 831 Duplicate Candidates Were Still Referenced

**What happened**  
Long video and MV projects go through dozens of experimental runs, copying character sheets, empty room backgrounds, and reference WAVs into every test folder. Scanning one MV project surfaced **831 duplicate candidates (~1.5 GiB logical size)**. Auditing references revealed **402 were still referenced** by scripts, records, or configs, 44 had ambiguous names, and 11 required protection checks—none were deleted blindly.

**Root cause**  
Theoretical duplicate byte count is not the same as safe-to-reclaim disk space. Hunting through nested date folders is slow, yet blind deduplication breaks old scripts and project histories.

**Fix: Single-Master Asset Pool + Hard Links + Review-First Cleanup**
- Store reusable finals once inside `_Library/` with a zero-backend offline HTML browser searchable by human names, tags, and legacy filenames.
- Use same-volume **hard links** so legacy projects point to the master copy with zero duplicate storage; never overwrite in place (save-as-new), letting `refresh_catalog.py` catch drift via SHA-256.
- Run [tools/review_duplicates.py](../../tools/review_duplicates.py) first, check both Markdown links and dynamic script references, get explicit approval, and send deleted files to the OS Recycle Bin / Trash only.

---

## 07. Passing Automated QA ≠ Good Final Video (15-Window Short Film)

**What happened**  
A 15-window AI short film (33 shots, 2,827 frames, 24fps, 1344×768, 117.79s) passed every automated gate: prompt/reference hashes, Whisper dialogue alignment, cut-point timestamps, and window-seam metrics. Frame-by-frame human review still caught three visual failures:
- **Double doors in one frame**: around 100.7s a second door frame appeared on the right, putting **two doors in frame at frame 2447**;
- **Cross-window prop drift**: star-shaped glasses placed on a cabinet disappeared in later windows, and surrounding props shifted in the pickup close-up;
- **Action target miss**: the prompt specified a hand on the doorknob, while the render placed it on the brother's upper arm (natural acting, but a prompt-execution miss).

Five targeted cuts removed **207 frames (8.625s)** to eliminate the double-door shot. For 1080p delivery, a 9-variant equal-size comparison rejected a flickering 2× super-resolution pass in favor of a slightly softer, temporally stabilized 1080p upscale (full data in [15-Window Production Review](../../examples/en/shunlu-15-window-production-review.md)).

**Root cause**  
Automated scripts verified text alignment and seam smoothness, not spatial asset continuity; windowed video models do not reliably preserve off-screen prop state across 70+ seconds.

**Fix: Layered QA + Separating Facts from Inferences**
1. **Three distinct QA gates**: text/parameter checks, automated metrics, and human visual review—passing the first two never proves the final cut is clean.
2. **Separate observations from hypotheses**: record exact frame numbers for what was seen, and mark causal explanations as "inference" so unverified guesses don't harden into future rules.
3. **Design with model boundaries**: avoid staking core continuity on props that leave the frame for many consecutive windows.
