# 离线视觉素材浏览器

[English](./README.en.md)

一个零后端、纯静态的本地视觉素材浏览器。双击 `asset-browser.html` 就能在浏览器里看缩略图、按中文名/标签/旧文件名搜索并复制本地路径；不需要启动服务器，也不需要联网。

> 仓库里的 `tools/asset-browser-demo/` 只是**只读示例**（3 张占位图，界面会显示“示例库”提示，且拒绝刷新）。真正使用时请用 `tools/init_library.py` 在仓库外建立自己的素材库。

## 建立个人素材库

在仓库根目录执行：

```bash
python tools/init_library.py D:\Assets\_Library
```

- 目标必须是一个**尚不存在的新目录**，且不能在仓库或任何 Git 仓库内（防止私人素材被误提交）。
- 脚本会复制浏览器和刷新脚本，并建好空分类：`Characters/`、`Scenes/`、`Props/`、`Poses/`、`Video/`、`Audio/`、`00-Inbox/`、`_meta/thumbs/`。
- 类型不合要求或目标已存在时脚本会拒绝并退出，不会覆盖已有文件。

建好后，把角色四视图、场景空景、道具参考、音色 WAV 等放进相应分类，或随手丢进 `00-Inbox/`。

## 日常使用

1. 把新定稿放进 `00-Inbox/` 或对应分类文件夹。
2. 运行刷新脚本：
   - Windows 可双击 `refresh_catalog.cmd`，或运行 `python refresh_catalog.py`；
   - 可选参数：`--verify`（重算全部原件 SHA-256，做一次完整核验）、`--rebuild`（忽略缓存，重建全部预览）。
   - Windows `.cmd` 会依次尝试 `ASSET_PYTHON` 环境变量指定的 Python、`py -3`、`python`，要求 Python 3.10+。
3. 用浏览器打开同一目录下的 `asset-browser.html`，按 F5 刷新。
4. 界面右上角 `中文 / English` 可切换双语；默认跟随浏览器语言。

## 素材元数据（`_meta/catalog_meta.json`）

每个素材一条登记对象，全部字段可选，未登记的素材也能显示（以文件名为标题）：

```json
{
  "rel": "Characters/DemoHero/HeroA-StageOutfit-Turnaround.png",
  "title": "HeroA - Stage Outfit Turnaround (角色四视图示例)",
  "tags": ["DemoProject", "Character", "Turnaround", "四视图"],
  "aliases": ["01_Hero_sheet.png", "Shot1 Pic1"],
  "project": "2026-Sample-Short",
  "sha256": "9d7e32b6f9ab15f8806b66c023d0e3cf1a4eedca50ac63a2718f090473414b50",
  "legacy_rel": "00-Inbox/old-location.png"
}
```

- `rel`：相对素材库根的路径（必填，同一路径不能重复登记）。
- `sha256`：填写后锁定内容。原件被覆盖或改坏时刷新会报 `Content changed` 并暂不展示该条。
- `legacy_rel`：历史硬链接路径。若该路径不是同一份文件（硬链接被拆开或缺失），刷新会报 `Hard link changed`。
- `aliases`：旧文件名或分镜里的称呼，方便搜到旧名。
- 修改后运行 `--verify` 可做一次全量重算核验。

## 刷新脚本做了什么

- 按 `(路径, 大小, mtime_ns, 设备号, inode)` 做增量缓存：无变化时不重算哈希、不重解码。
- 缩略图单独存为 `_meta/thumbs/<sha256前缀>.webp`（预览图 740×560 内），不会把图片塞进 `catalog.js`。
- 同一 SHA-256 的不同路径合并为一条并列入复核项（不会自动移动或删除任何文件）。
- 已登记的素材换了位置时，按 SHA-256 找回原登记信息，并提示核对（`Confirm move`）。
- 所有异常只写“类型 + 相对路径 + 检查提示”，不把本机绝对路径和异常原文写进 `catalog.js`。
- 缺少 Pillow 时图片会改走 FFmpeg 生成缩略图；两者都没有时该条进入复核清单，不会中断其它文件。WAV 可直接用标准库读取；其它音视频需要 `ffmpeg` 和 `ffprobe`。
- 出现需要复核的事项时退出码为 2，全部通过为 0。

支持的图片：`.png .jpg .jpeg .bmp .webp .gif`；视频：`.mp4 .mov .mkv .webm`；音频：`.wav .flac .mp3 .m4a`。

## 依赖

- 必需：Python 3.10+。
- 可选：`Pillow`（图片缩略图与 WebP 编码；`pip install -r requirements.txt`）。没有 Pillow 时图片预览依赖 FFmpeg。
- 没有 Pillow、也没有 FFmpeg 时：刷新仍可运行，只是图片/视频只登记元数据并在复核清单提示。
- 可用环境变量 `FFMPEG_BIN` 指定 ffmpeg 可执行文件；同目录或 `PATH` 里的 `ffprobe` 会被自动使用。

## 快速自检

```bash
python tools/check_env.py
```

它会只读检查 Python、Pillow、FFmpeg 与 Windows 目录联接能力，不安装任何东西。

## 隐私与 Git

- 示例库与个人库是分开的：`tools/asset-browser-demo/` 里的演示文件只保留白名单内的示例；个人库建在仓库外，不归 Git 管。
- 素材缩略图与 `catalog.js` 只存在本地，不要把它们提交到公开仓库。