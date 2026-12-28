# *Shunlu*: A 15-Window Long-Chain Production Review

[简体中文版](../zh/顺路-15窗创作复盘.md) | [Back to Home](../../README.en.md) | [Practical Guide](../../docs/en/GUIDE.md) · [Lessons](../../docs/en/LESSONS.md)

> A **real** long-chain production: a 15-window short drama taken through storyboard review, prompt and reference binding, generation, automatic QA, frame-by-frame continuity review, five cuts and a 1080p upscale trade-off. It is not here to show a tidy process; it lays out what this exploration left behind — what the next stage or next session can reuse directly, what holds only for this project, and what is still inference. Dates: 2026-12-27 night to 12-28 (work titles kept; accounts, credentials and absolute local paths removed).
> All numbers come from the project's own records (`试跑记录.md`, `顺路_连戏与剪辑复核.md`, etc.); **observed facts, avoided paths and post-hoc inference** are kept apart.

---

## 1. In a Long-Chain Production, What Does Each Stage Leave for the Next?

| Stage | Output | Reusable evidence left behind (so the next session need not ask again) |
| :--- | :--- | :--- |
| Storyboard / review | 15-window English prompts, Chinese parallel text, parameter and reference bindings | `beats.txt`, parallel markdown, `args.json`, `SHA256.txt` |
| Generation | The full 15-window film in one long render | `run.log`, `exit_code.txt`, the 1344×768 MP4, run record |
| QA | Audio / picture / cuts / seams / hands / lips, item by item | `验收帧/` key-frame sheets, `accept_*.py`, `accept_video_metrics.json`, the continuity review note |
| Post & trade-off | Five-cut edit, 2× upscale comparison, stabilised 1080p (version M) | "五刀剪辑版 / 2× 超分版 / 稳纹 1080p 版" sections and `开场超分对照_02/` |

These stages may happen back to back in one session, or resume next day, or continue in another client — in every case **the next session cannot read the previous conversation**. What lets work continue is not "memory" but checkable files in the same folder: **paths, versions, measured numbers and open questions**.

---

## 2. Before Starting: Pin Down "What This Version Is"

| Item | Actual value |
| :--- | :--- |
| Work | *Shunlu*, an after-hours dressing-room short drama spun off from *Call Me Little Bird* |
| Structure | W00–W14: 15 windows / 33 shots |
| Output | 24 fps, 1344×768, 2,827 frames, 117.792 s |
| Window params | 209-frame windows, 22-frame overlap, blend `warmup:4:5`, rope local |
| Generation | Hybrid (fl2va + ref2va), Pika LoRA, LCM sampling, seed 121804 |
| Runtime | Tela 0.6.1, RTX 5060 8GB |
| References | 4 images: `01_Robin_sheet.png` (13 windows), `02_Room.png` (all), `03_Sunday_sheet.png` (12), `04_Sunday_fan.png` (13) |
| First frame | `A01_first.png` |
| Voices | `R_A08.wav` (Robin S1, 6.885 s), `S_A02.wav` (Sunday S2, 6.184 s) |
| Prompt | `beats.txt` (English body; Chinese only inside `<d>[Chinese] …</d>`) |
| Freeze check | Prompt and reference-binding SHA-256 in `SHA256.txt`; `args.json` records submitted parameters |

**Version point:** changing one prompt word is a new version. Four stray `retention_analysis` notes were removed after review, and `beats.txt`, the parallel text, `input.json.beats_sha256` and `SHA256.txt` were updated together — **version identity comes from matching hashes, not memory**.

---

## 3. Generation and Automatic QA: The "Pass" on Paper

- Started 2026-12-28 02:03:48, finished 04:02:51: **7,143.6 s (1 h 59 m)**; 15/15 windows completed in order, `exit_code.txt` = `EXIT_CODE=0`.
- 67,074,976 B (≈67.07 MB); all 2,827 frames decoded.
- **Dialogue:** Whisper medium (word timestamps) + small cross-check; 7 dialogue passages / **21 `<d>` blocks all heard**, in order, no missing lines, no prompt leakage, no ghost voices; 4 off-screen-voice shots really have only off-screen voice.
- **Cuts & seams:** 32 planned cuts, 28 within ±3 frames of plan, 4 early (max 0.417 s; all on the correct next-shot content). 14 window seams had boundary frame differences 0.46–6.36 vs cut peaks 45–93; `seam_l1_mean=0.0701`.
- **Form checks:** the star-mirror line (on → off → on cabinet → fingers leave → picked up → worn again) holds; the pink lightstick stays in the left hand, the black armband on the right upper arm; no extra fingers, clipping, subtitles or watermarks.
- Verdict in the run record: **deliverable (passed)**.

> Note: "holds" covered characters, hand side, the lightstick/mirror main line and cuts; **spatial asset consistency was not yet a hard criterion** — that was written up later.

---

## 4. Frame Review: Three Problems Found After Automatic QA

| Check | What the film shows (fact) | Reference |
| :--- | :--- | :--- |
| Where the star mirror stays | At 39.8 s the mirror, vase and gold star ornament are visible on the cabinet; not identifiable when the cabinet reappears at 52.1, 84.8, 99.9 s; visible again in the 107.7 s pick-up close-up, with vase/ornament relations unlike when it was put down | `beats.txt` lines 158, 187, 202, 395, 440, 449, 480; `args.json` 67–80; W05 first shot still has the mirror; W06–W12 never define the glasses; one interior image throughout |
| Which door | At 99.9 s the original door and low cabinet are visible; from ~100.7 s a second door frame enters at right; **frame 2447 shows both doors** (W13 starts at frame 2431) | W12 bottom-right and W13 top-row key frames; `beats.txt` 414, 447 ask for a continuous move right |
| Action | At ~104.3 s her white glove rests on the brother's upper arm | `beats.txt` 448 specifies the hand on the door handle. Acceptable performance and accurate action are separate judgements |

**Inference, not in the source text** (as recorded): continuous moving right and the missing "glasses on the table" state reference deserve a design check; but the film **cannot prove** the two close-ups are different cabinets, that the missing mirror caused the extra door, or that the same drift will recur.

**Post-hoc design-layer analysis** (run record, "复盘补充"): original QA covered characters, hand side, the main prop line and seams, not spatial consistency; this was a single 15-window run, `--first-frame` anchored only W00, `--keyframe-until 0`, the mirror left the screen from W05 to W12 (~9 windows); references had only the on-face `04_Sunday_fan.png`, no "taken off / laid down" state reference, no local set reference for W13/W14's table or right door; the script then brought a key prop back after ~70 s off-screen, amplifying the model's weakness into a continuity error.

**Lesson:** technical QA passing ≠ a clean film; **watching the film is its own layer of QA**. If this is not written down, the next project will again treat "automatic pass" as "no problem".

---

## 5. Five Cuts: Record First, Cut, Then Recompute

| Frames removed (start incl., end excl.) | Seconds in original | Purpose |
| :--- | :--- | :--- |
| 376–406 | 15.667–16.917 | cut to the glow stick after the head lowers |
| 559–593 | 23.292–24.708 | cut to the glance after the smile settles |
| 1654–1717 | 68.917–71.542 | cut to the two-shot after standing up |
| 1875–1902 | 78.125–79.250 | shorten the wait for an answer after a blink |
| 2412–2465 | 100.500–102.708 | cut to the door-edge close-up, **avoiding the two doors** |

- Total removed: **207 frames (8.625 s)**; edit is 1344×768, 24 fps, **2,620 frames, 109.166667 s**; original untouched.
- The fifth cut avoids W13's double doors; **W14 G33's final door is still another design**, so spatial inconsistency is not fully removed; door handle and ornaments still need review.
- 8 ms fade at each cut; the edit record says Whisper medium rechecked the new timeline and 7 passages / 21 dialogue blocks were retained. The later review note also states: **this claim comes from the run record; the edit's full audio was not independently re-listened here**.
- **Recomputation:** decode preview and edit with FFmpeg at `scale=56:32:flags=area,format=gray`, keep frame order; drop the listed spans from the preview, align frame by frame with the edit, average same-position absolute luma difference. Across 2,620 pairs: mean 0.815, max 1.145. Low-res comparison supports cut positions and order, not fine picture, lips or dialogue.
- Edit SHA-256: `b28f705af6a681733183944b8fef2b1a15dfcd9b21a4b15d782894c2bd85571e`.

---

## 6. 1080p Trade-Off: A Sharper Single Frame ≠ Smoother Playback

- **How the issue surfaced:** the first 2× upscale (RelayVSR ×2, detail 1.00, interval 15) jumped periodically in the window stage at about **0.67, 1.29, 1.92, 2.54 s**, with no matching spikes in the original; hair and costume kept crawling. The user also saw moiré-like ripples in a plain upscale; the cause is undetermined.
- **Compare at equal size:** 9 versions were built (A–F at 2688×1536; T/P/M at 1890×1080), measuring luma/chroma frame differences on the same stage region instead of judging faces alone.
- **Version M, accepted by the user:** processes the **768p edit** directly, not RelayVSR output; half-resolution DIS Medium optical flow aligns neighbours, unreliable neighbour weights reduced by matching error (per-neighbour cap 0.78), light low-pass (luma mix 0.58, change cap ±4.5, chroma 0.45), then bicubic to 1890×1080, CRF 16. The 32 cuts are mapped to the new timeline: 2,554 frames use two neighbours, 66 boundary frames use only one side.
- **Cost:** slightly softer edges. Across the whole film M's Sobel-amplitude ratio to plain bicubic has a median of 0.901 (opening 72 frames about 0.91), in exchange for less window jumping and hair/costume difference.
- **Boundary:** this does not prove M fixes every moiré; changing source, codec, upscaler weights, cuts, output size or playback scale requires re-testing. M full-film SHA-256: `ce07d73476d1264e89b7f16f312bfa6d299ad43b68f5fccaafb051512f79c5e0`.
- The record also states: "this experiment did not compare native high-resolution generation of the same shot." **Never conclude beyond the evidence.**

---

## 7. Continuation Card: Five Lines for the Next Session

1. **Where it stopped:** 15-window original, 109.17 s five-cut edit, 2× comparison and M stabilised 1080p are all done and accepted; M is the user-confirmed version.
2. **Adopted version:** the 1,890×1,080, 2,620-frame M file; parameters and hash in the run record.
3. **First next action:** review door handle and ornaments after the last cut (2412–2465); if a new version is made, redesign per "laid down/picked up in the same or adjacent shot + fixed first/last frames + dedicated prop-state reference".
4. **Do not retry:** do not use direct RelayVSR 2× as final 1080p (periodic jumping); do not treat "dialogue blocks retained after editing" as independently re-listened; do not re-run the 2-hour film for a 0.42 s cut offset.
5. **Open points:** causes for mirror/two doors/hand landing are inference; moiré cause undetermined; door handle and ornaments after the last cut still need review; all with record sources.

---

## 8. What Gets Kept vs What Stays in the Project

| Item | Where | Why |
| :--- | :--- | :--- |
| Layered QA (text/params → automatic metrics → watch film); avoid long off-screen exits for key props; same-size upscale comparison with motion frames | General lesson (see [Lessons Learned #07](../../docs/en/LESSONS.md#07-passing-automated-qa--good-final-video-15-window-short-film)) | Applies beyond this project |
| Cut frame numbers, film hashes, per-window reference bindings | Only in the project's `15-records/` and `_project.md` | Expire with material or version |
| Choosing M over RelayVSR 2× | Project home adopted table + this case | Needed when the project reopens |
| "Automatic QA passed but frame review found continuity issues" | Project record + case | Shows why the film-watching layer cannot be skipped |

---

## 9. Where to Recompute (all inside the project folder)

- Records: `试跑记录.md`, `顺路_连戏与剪辑复核.md`, `beats.txt`, `args.json`, `SHA256.txt`
- Data: `ffprobe.json`, `audio_transcript.json`, `accept_video_metrics.json`, `开场超分对照_02/work/comparison.json`, `开场超分对照_02/work/moire-1080.json`
- Images: `验收帧/` (cut overview, window seams, per-shot key frames, hand-side checks) and the `开场超分对照_02/` comparison pages

> After changing version, speed or trimming, re-locate seconds and frame numbers; the numbers here hold only for the versions above.