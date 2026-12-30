"""后期：把开头钩子文字和字幕直接压进视频，输出可以直接发布的成片。

  python burn_captions.py 视频.mp4 成片.mp4 --hook "cafe sizes are getting out of hand" --srt 字幕.srt

和 make_jianying_draft.py 的区别：
  这个脚本全自动，直接出 mp4，但样式固定（白字黑边加粗）。
  make_jianying_draft.py 出的是剪映草稿，可以手动改字体和位置，但要自己点导出。

需要 ffmpeg 和 ffprobe 在 PATH 里。全程在本机运行。
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path


def video_size(path):
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height", "-of", "json", str(path)])
    stream = json.loads(out)["streams"][0]
    return stream["width"], stream["height"]


def read_srt(path):
    """读 srt 文件，返回 [(开始秒, 结束秒, 文字), ...]。"""
    cues = []
    blocks = re.split(r"\n\s*\n", Path(path).read_text(encoding="utf-8-sig").strip())
    for block in blocks:
        lines = block.strip().splitlines()
        timing = next((i for i, line in enumerate(lines) if "-->" in line), None)
        if timing is None:
            continue
        start, end = (srt_seconds(t) for t in lines[timing].split("-->"))
        text = " ".join(lines[timing + 1:]).strip()
        if text:
            cues.append((start, end, text))
    return cues


def srt_seconds(stamp):
    hours, minutes, seconds = stamp.strip().replace(",", ".").split(":")
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def ass_time(seconds):
    return f"{int(seconds // 3600)}:{int(seconds % 3600 // 60):02d}:{seconds % 60:05.2f}"


def build_ass(width, height, hook, hook_seconds, cues):
    """生成字幕样式文件。字号和位置按画面高度等比缩放。"""
    scale = height / 1344
    sub_size, hook_size = round(50 * scale), round(56 * scale)
    side = round(60 * scale)
    sub_bottom = round(330 * scale)   # 字幕离底边的距离：避开 TikTok 底部的按钮和文案
    hook_top = round(120 * scale)     # 钩子文字离顶边的距离

    lines = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {width}", f"PlayResY: {height}", "WrapStyle: 0", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Italic, "
        "BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV",
        # Alignment 2 = 底部居中，8 = 顶部居中
        f"Style: Sub,Arial,{sub_size},&H00FFFFFF,&H00000000,&H00000000,-1,0,1,4,0,2,{side},{side},{sub_bottom}",
        f"Style: Hook,Arial,{hook_size},&H00FFFFFF,&H00000000,&H00000000,-1,0,1,5,0,8,{side},{side},{hook_top}",
        "", "[Events]", "Format: Layer, Start, End, Style, Text",
    ]
    if hook:
        lines.append(f"Dialogue: 1,{ass_time(0)},{ass_time(hook_seconds)},Hook,{hook}")
    for start, end, text in cues:
        lines.append(f"Dialogue: 0,{ass_time(start)},{ass_time(end)},Sub,{text}")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description="把钩子文字和字幕压进视频")
    parser.add_argument("video")
    parser.add_argument("output")
    parser.add_argument("--hook", help="开头的钩子文字，显示在画面上方")
    parser.add_argument("--hook-seconds", type=float, default=3.5)
    parser.add_argument("--srt", help="字幕文件，显示在画面中下部")
    args = parser.parse_args()
    if not args.hook and not args.srt:
        sys.exit("至少给 --hook 或 --srt 其中一个")

    width, height = video_size(args.video)
    cues = read_srt(args.srt) if args.srt else []
    ass_text = build_ass(width, height, args.hook, args.hook_seconds, cues)

    # ffmpeg 的字幕滤镜对 Windows 路径里的冒号很挑剔，所以把样式文件放进临时目录，
    # 并让 ffmpeg 在那个目录里运行，这样滤镜里只用写文件名。
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "captions.ass").write_text(ass_text, encoding="utf-8")
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", str(Path(args.video).resolve()),
             "-vf", "ass=captions.ass", "-c:v", "libx264", "-crf", "18",
             "-c:a", "copy", "-movflags", "+faststart", str(Path(args.output).resolve())],
            check=True, cwd=tmp)
    print(f"完成：{args.output}（钩子文字：{'有' if args.hook else '无'}，字幕 {len(cues)} 句）")


if __name__ == "__main__":
    main()
