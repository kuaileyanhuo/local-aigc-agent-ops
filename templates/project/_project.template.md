---
title: <作品全名 Canonical Work Title>
aliases: [<短名 Short Name>, <旧工作名 Former Working Title>]
canonical_drive: D
status: in-progress # in-progress / delivered / published / dropped
updated: YYYY-MM-DD
retired_branches: []
---

# <作品全名 Canonical Work Title>

> 本项目的唯一入口。可复用素材放全局素材库并在这里写引用；不要让首页只剩一句“见聊天记录”。
> Single entry point for this project. Reusable media live in the global vault and are referenced here; never leave "see chat history" as the state.

## 目标（一句话） / Goal (one sentence)

- <这部作品要交付什么、给谁看。 / What this work delivers and for whom.>

## 下一步从这里开始 / Start of the Next Step

- **采用版本 Adopted version:** `<文件 / 目录 / 版本号>` — <为什么是它 / why this one>
- **当前未完成 Unfinished:** <一件具体的事 / one concrete item>
- **第一步 First action:** <打开哪个文件、跑哪条命令 / which file to open, which command to run>

## 当前交付物 / Current Deliverable

- **状态 Status:** 进行中 In progress
- **最新版本 Latest render:** `./30-deliverables/<filename>`
- **提示词 / 参数记录 Prompt / parameter log:** `./15-records/<filename>`

## 复用的素材库正本 / Referenced Vault Assets (Single Source of Truth)

| 槽位 / 角色 Slot / Role | 人话名 Human Name | 素材库路径 Canonical Vault Path |
| :--- | :--- | :--- |
| 图 1 · 主角 Picture 1 · Hero | 主角 - 舞台装三视图 Hero - Stage Outfit Turnaround | `<ASSETS_ROOT>/_Library/Characters/DemoHero/HeroA-StageOutfit-Turnaround.png` |
| 图 2 · 场景 Picture 2 · Scene | 后台休息室 - 夜窗空景 Backstage Lounge - Night Window (empty) | `<ASSETS_ROOT>/_Library/Scenes/Interior/BackstageLounge-NightWindow-Empty.png` |
| 图 3 · 道具 Picture 3 · Props | 星镜与应援棒参考 Star glasses & lightstick ref | `<ASSETS_ROOT>/_Library/Props/Stage/StarGlasses-Lightstick-PropRef.png` |

## 采用表 / Adopted Shots / Clips

| 序号 Order | 镜头 / 片段 Shot / Clip | 采用文件 / 版本 Adopted File / Version | 提示词与参数 Prompt & Params | 验收 QA |
| :--- | :--- | :--- | :--- | :--- |
| 01 | 开场 Opening | `./10-generated/shot01.mp4` | `./15-records/shot01_prompt.txt` | 已过自动验收 / auto QA passed |

## 已否分支（不要重试） / Retired Branches (Do Not Retry)

- `<方案 Approach>`：<否掉原因 why rejected>；<重新考虑需要什么新证据 what new evidence would reopen it>

## 关键取舍与验收证据 / Key Trade-Offs & QA Evidence

- 只记会改变后续运行或防止重复失败实验的决定；区分“实际发生 / 提前避开 / 仍属推断”。
- Record only decisions that would change future runs or prevent repeating a failed experiment; label actual / avoided / inferred.

## 未决问题 / Open Questions

- <哪些是已确认事实，哪些是未验证推断、怎么验证。 / What is confirmed, what is unverified inference, how to test.>