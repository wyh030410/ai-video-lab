"""给成片加开头钩子文字（和可选的字幕），生成一个剪映草稿。

依赖开源项目 VectCutAPI（https://github.com/sun-guannan/VectCutAPI）。
用它的 Python 环境运行，并用 --vectcut 指明它的安装位置：

  python make_jianying_draft.py 成片.mp4 --hook "when your family won't let you lie about your age"
  python make_jianying_draft.py 成片.mp4 --hook "..." --srt 字幕.srt --hook-seconds 3

草稿会出现在剪映首页的草稿列表里，打开检查后手动导出。
需要 ffprobe 在 PATH 里。全程在本机运行，不上传任何文件。
"""
import argparse
import os
import sys

ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("--hook", help="开头的钩子文字")
ap.add_argument("--hook-seconds", type=float, default=3.5)
ap.add_argument("--srt", help="字幕文件（可选）")
ap.add_argument("--vectcut", default=os.environ.get("VECTCUT_HOME", r"F:\ai-content\tools\vectcut"))
ap.add_argument("--drafts", default=os.path.expandvars(
    r"%LOCALAPPDATA%\JianyingPro\User Data\Projects\com.lveditor.draft"), help="剪映草稿文件夹")
a = ap.parse_args()

video = os.path.abspath(a.video)
if not os.path.isfile(video):
    sys.exit(f"找不到视频：{video}")
if not os.path.isdir(a.drafts):
    sys.exit(f"找不到剪映草稿文件夹：{a.drafts}")
if a.srt and not os.path.isfile(a.srt):
    sys.exit(f"找不到字幕文件：{a.srt}")

os.chdir(a.vectcut)            # VectCutAPI 按当前目录找模板
sys.path.insert(0, a.vectcut)
from add_video_track import add_video_track
from add_text_impl import add_text_impl
from add_subtitle_impl import add_subtitle_impl
from save_draft_impl import save_draft_background
from save_task_cache import create_task

W, H = 1080, 1920
draft_id = add_video_track(video_url=video, width=W, height=H, start=0, target_start=0)["draft_id"]

if a.hook:
    add_text_impl(text=a.hook, start=0, end=a.hook_seconds, draft_id=draft_id,
                  transform_y=0.68, font_size=11.0, font_color="#ffffff",
                  border_color="#000000", border_width=40.0, bold=True,
                  width=W, height=H, fixed_width=0.82)
if a.srt:
    add_subtitle_impl(srt_path=os.path.abspath(a.srt), draft_id=draft_id, font_size=8.0,
                      font_color="#FFFFFF", border_color="#000000", border_width=40.0,
                      bold=True, transform_y=-0.62, width=W, height=H)

create_task(draft_id)
out = save_draft_background(draft_id, a.drafts, draft_id, auto_deploy=False)
if not out:
    sys.exit("草稿生成失败，看上面的日志")
print(f"\n草稿已生成，在剪映里找这个名字：{draft_id}")
