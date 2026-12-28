"""Read-only capability check. 只报告检测结果，不安装软件。"""
import os
import shutil
import sys
from pathlib import Path

try:
    from PIL import features, Image
    pillow = features.check("webp") and hasattr(Image, "Resampling")
except (ImportError, OSError):
    pillow = False

exe = os.environ.get("FFMPEG_BIN") or shutil.which("ffmpeg")
ff = Path(exe) if exe else None
probe = ff.with_name("ffprobe" + ff.suffix) if ff else None
media = bool(ff and ff.is_file() and (probe.is_file() or shutil.which("ffprobe")))
print("Python", sys.version.split()[0])
print("Pillow + WebP", pillow)
print("FFmpeg + ffprobe (files / 文件)", media)
print("Image refresh / 图片刷新", pillow or media)
print("Video tools / 视频工具", media)
print("Windows junctions / Windows 目录联接", os.name == "nt")
raise SystemExit(0 if sys.version_info >= (3,10) else 1)
