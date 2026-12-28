# tools/ Reference

[简体中文](./README.md)

This directory provides 5 local scripts. Every script defaults to **read-only inspection** or a **single explicit action**, makes zero network calls, installs nothing, and contains no hardcoded local paths.

| Script | Purpose | Platform |
| :--- | :--- | :--- |
| `check_env.py` | Read-only check for Python / Pillow / FFmpeg / linking | All |
| `init_library.py` | Initialize a blank personal asset library outside the repo | All |
| `link-skills.ps1` | Per-skill Windows directory junction linker / unlinker | Windows |
| `link-skills.sh` | Per-skill symlink linker / unlinker | macOS / Linux |
| `review_duplicates.py` | Read-only multi-directory duplicate scanner (JSON output) | All |

## check_env.py

```bash
python tools/check_env.py
```

Prints environment checks only. Exits 0 if Python ≥ 3.10, otherwise 1.

## init_library.py

```bash
python tools/init_library.py <new_dir>
```

Creates an empty personal asset library outside the repository. Refuses if the target already exists or sits inside a Git repository. See [asset-browser-demo/README.en.md](./asset-browser-demo/README.en.md).

## link-skills.ps1 (Windows)

```powershell
# Preview plan
./tools/link-skills.ps1 -SharedSkillsDir D:\AI\_shared\skills `
  -TargetSkillsDirs C:\Users\me\.agentA\skills, C:\Users\me\.agentB\skills -DryRun

# Link individual skills
./tools/link-skills.ps1 -SharedSkillsDir D:\AI\_shared\skills -TargetSkillsDirs C:\Users\me\.agentA\skills

# Safely unlink only matching junctions
./tools/link-skills.ps1 -SharedSkillsDir D:\AI\_shared\skills -TargetSkillsDirs C:\Users\me\.agentA\skills -Unlink -DryRun
```

Requires PowerShell 7 (`pwsh`). Links only real directories containing `SKILL.md`, preserves existing non-matching items as `[Conflict]`, and unlinks without recursive deletion.

## link-skills.sh (macOS / Linux)

```bash
chmod +x tools/link-skills.sh

# Preview plan
./tools/link-skills.sh --shared ~/AI/_shared/skills --target ~/.claude/skills --target ~/.codex/skills --dry-run

# Link individual skills
./tools/link-skills.sh --shared ~/AI/_shared/skills --target ~/.claude/skills

# Safely unlink only matching symlinks (uses rm without -r)
./tools/link-skills.sh --shared ~/AI/_shared/skills --target ~/.claude/skills --unlink --dry-run
```

## review_duplicates.py

```bash
python tools/review_duplicates.py <preferred_library_root> <other_dirs...>
```

Read-only JSON output to stdout; **never deletes, moves, or modifies files**. Distinguishes hard-link aliases (`same_file_aliases`) from independent duplicate copies, marks `link_count > 1` items as `protect-linked`, and reports `candidate_bytes` (theoretical review volume, not safe-to-delete space). See [Practical Guide](../docs/en/GUIDE.md#5-single-master-asset-pool--cleanup-red-lines).
