# DEPRECATED — 已废止规则与被取代的结论（模板） / Retired Rules & Superseded Conclusions (Template)

> **为什么有这个文件：** 只在原处标“已废止”拦不住 Agent 读到并照做。把被取代的正文**整段移到这里**，原处只留一行指针。
> **Why this file exists:** marking a rule "deprecated" in place does not stop agents from reading and following it. Move the superseded prose here in full, and leave only a one-line pointer at the original location.

> 正常执行时 Agent **不要加载本文件**；只在追溯或核对旧结论时查。
> Agents do NOT load this file during normal work; open it only to trace history.

---

<a id="example-2026-01-01"></a>
## 示例：旧的 0.5 秒固定抽帧规则 / Example: Old 0.5s Fixed Sampling Rule

- **废止日期 / Retired on：** `YYYY-MM-DD`
- **原 asof 与依据 / Original `asof` & basis：** `YYYY-MM-DD` / 某次账号分类任务的一次性用户要求（P3 被误升为 P1） / Ad-hoc user request for one account-classification task (P3 mistakenly promoted to P1)
- **替代项 / Superseded by：** `GUIDE.md` §3.2（采样率由测量目标推导 / derive sampling rate from what is being measured）
- **废止原因 / Why retired：** 固定 0.5 秒抽帧在硬切转场分析中造成严重欠采样 / fixed 0.5s frame extraction caused severe undersampling in hard-cut analysis
- **判据 / 验证方式 / 失效条件 / Basis / Verification / Expiry：** 见原结论四项，随正文一并移入；若无则写“原未记录（非原文）”。

~~~~~markdown
（把被取代的原文整段放这里，留作核查用；注意：若内容涉及凭据或私人信息，先脱敏或只留结构。
Move the exact superseded text here for auditability; desensitize credentials or private information first.)
~~~~~

---

> 原处只留一行指针，例如 / Leave only a pointer at the original place, e.g.:
> `[已废止 YYYY-MM-DD] 关于<主题>的旧结论已移出 → DEPRECATED.md#example-2026-01-01（现行见 <位置>）`