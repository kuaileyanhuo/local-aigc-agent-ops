# tools/ 工具说明

[English](./README.en.md)

本目录提供 5 个本地脚本，全部默认**只读检查或只做显式指定的一步操作**，不联网、不安装软件、不包含任何本机硬编码路径。

| 脚本 | 作用 | 平台 |
| :--- | :--- | :--- |
| `check_env.py` | 只读检查 Python / Pillow / FFmpeg / 联接能力 | 全平台 |
| `init_library.py` | 在仓库外创建空白的个人素材库 | 全平台 |
| `link-skills.ps1` | 逐 Skill 建/删 Windows 目录联接（Junction） | Windows |
| `link-skills.sh` | 逐 Skill 建/删符号链接（Symlink） | macOS / Linux |
| `review_duplicates.py` | 只读扫描多目录重复文件，输出 JSON 待审清单 | 全平台 |

## check_env.py

```bash
python tools/check_env.py
```

只打印检测结果，不安装、不修改任何东西。Python ≥ 3.10 时退出码为 0，否则为 1。

## init_library.py

```bash
python tools/init_library.py <新目录>
```

在仓库外新建一个空的个人素材库（复制 `asset-browser.html`、`refresh_catalog.py`、`refresh_catalog.cmd`、两份 README，建立空分类目录与空的 `catalog_meta.json` / `catalog.js`）。目标已存在、位于仓库内或某个 Git 仓库内时直接拒绝，不覆盖任何文件。详见 [asset-browser-demo/README.md](./asset-browser-demo/README.md)。

## link-skills.ps1（Windows）

`-SharedSkillsDir` 是存放共享技能的根目录（每个子目录须含 `SKILL.md`）；`-TargetSkillsDirs` 是一个或多个要接入的 Agent 的 `skills` 目录。

```powershell
# 先预览计划
./tools/link-skills.ps1 -SharedSkillsDir D:\AI\_shared\skills `
  -TargetSkillsDirs C:\Users\me\.agentA\skills, C:\Users\me\.agentB\skills -DryRun

# 执行联接
./tools/link-skills.ps1 -SharedSkillsDir D:\AI\_shared\skills -TargetSkillsDirs C:\Users\me\.agentA\skills

# 只撤销“确实指向共享真源”的联接
./tools/link-skills.ps1 -SharedSkillsDir D:\AI\_shared\skills -TargetSkillsDirs C:\Users\me\.agentA\skills -Unlink -DryRun
```

安全边界：只联接含 `SKILL.md` 的真实文件夹；目标已有非同源同名项时打印 `[Conflict]` 并保留原项；撤销只删联接本身（不递归删除共享真源）；需 PowerShell 7（`pwsh`）。

## link-skills.sh（macOS / Linux）

```bash
chmod +x tools/link-skills.sh

# 先预览计划
./tools/link-skills.sh --shared ~/AI/_shared/skills --target ~/.claude/skills --target ~/.codex/skills --dry-run

# 执行联接
./tools/link-skills.sh --shared ~/AI/_shared/skills --target ~/.claude/skills

# 只撤销“确实指向共享真源”的符号链接（使用 rm，绝不加 -r）
./tools/link-skills.sh --shared ~/AI/_shared/skills --target ~/.claude/skills --unlink --dry-run
```

## review_duplicates.py

```bash
python tools/review_duplicates.py <优先保留的素材库根目录> <其它待查目录...>
```

只读扫描，结果以 JSON 输出到标准输出；**从不删除、移动或修改任何文件**。

- 按大小预筛，再逐字节比 SHA-256；同一文件（同设备 + inode，硬链接）记为 `same_file_aliases`，不算重复候选。
- 每个重复组选第一个根目录中的路径为 `proposed_keep`（仅作建议）；其余路径列入 `review`，带字节数、硬链接数、`references: "unchecked"`。
- 硬链接数 > 1 的项标为 `protect-linked`；单链接项标为 `manual-review`，其字节数计入 `candidate_bytes`（理论可审查体积，不等于可安全释放体积）。
- 清理流程与红线见 [实践指南](../docs/zh/GUIDE.md#52-清理与删除红线)。
