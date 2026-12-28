# 项目目录模板（`00/10/15/20/30/90`） / Project Directory Template (`00/10/15/20/30/90`)

只在真正的多步骤作品里使用这套分层——不要为五分钟的随手测试建空项目树。
Use this layout only for real multi-step work — never create an empty project tree for a five-minute throwaway test.

| 文件夹 Folder | 放什么 What Goes Here | 清理安全性 Cleanup Safety |
| :--- | :--- | :--- |
| `_project.md` | 项目首页：状态、采用表、已否分支、素材库引用 / Project home: status, adopted table, retired branches, vault references | 受保护 Protected |
| `00-inputs/` | 用户原始素材（源曲、剧本、参考截图），不可变 / Immutable user originals (source songs, scripts, reference captures) | 受保护 Protected |
| `10-generated/` | 本项目专属的生成片段、图片、分轨（不要重复拷贝素材库正本）/ Project-exclusive generated clips, images, stems (do not copy vault originals here) | 保留已采用项 Keep adopted items |
| `15-records/` | 可复现数据：提示词、种子、工作流 JSON、验收记录、取舍与续作记录 / Reproducibility data: prompts, seeds, workflow JSON, QA logs, trade-off and continuation notes | 受保护（文本很小）Protected (tiny text files) |
| `20-intermediates/` | 可再生的缓存：抽帧、临时转码、预览编码 / Regenerable caches: extracted frames, temp transcodes, preview encodes | 清理候选（先出清单）/ Cleanup candidate (manifest first!) |
| `30-deliverables/` | 最终成片、发布候选、封面 / Final exports, release candidates, cover art | 受保护 Protected |
| `90-archive/` | 被取代的实验，附一句为什么弃用 / Superseded experiments with brief reasons why dropped | 清理前复核 Review before cleanup |

> 写续作卡：按 `docs/*/GUIDE.md` 第四节写进本目录的 `_project.md` 或 `15-records/`。
> Continuation card: follow Section 4 of `docs/*/GUIDE.md` and write into `_project.md` or `15-records/`.