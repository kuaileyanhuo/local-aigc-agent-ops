# 结论层条目模板（四项证据） / Conclusion-Layer Entry Template (Four Fields)

> 放进所在领域的 `结论层/` 现行正文。**同一主题只保留一条现行结论**；被取代时全文移入 `DEPRECATED.md`。
> Goes into the live conclusion-layer file for a domain. **One live conclusion per topic**; when superseded, move it in full to `DEPRECATED.md`.

---

<a id="cl-a-01"></a>
### CL:<组>-<序号> <一句话结论 / One-line conclusion>

- **适用边界 / Scope:** <在什么任务、单位、对象、处理链路下成立 / task, unit, subject, pipeline where it holds>
- **asof:** `YYYY-MM-DD`
- **判据 / Basis:** 实测 / 原文 / 推断（`measured` / `source text` / `inferred`）— <一句说明 / one sentence>
- **验证方式 / Verification:** <可复现命令，或具体对照点（例如测哪一帧、看哪一个数）/ reproducible command or exact comparison point>
- **失效条件 / Expiry:** <什么变化会让它失效，例如换版本、换素材、工具升级 / what change invalidates it: new version, new source, tool upgrade>
- **来源 / Source:** <L1 原文文件+行号 / L2 的 CL id / 实测记录路径>；来自结论层请注明 / note if from the conclusion layer
- **指令强度 / Instruction strength（若写成规则 / if written as a rule）:** P1 长期原则 / P2 可验证判据 / P3 一次性参数（P1 Rule / P2 Criterion / P3 One-Off）

> 使用纪律：
> - 缺 `asof` / 判据 / 验证方式 / 失效条件 任意一项 ⇒ 降级为线索，先回 L1/L2 核实。
> - 读到过期结论先看失效条件，已成立就改引原文或新结论，并注明“已过期”。
> - 冲突时不要自行化解：两边都没写失效条件却矛盾 ⇒ 保留双方、标注并写进矛盾汇总。