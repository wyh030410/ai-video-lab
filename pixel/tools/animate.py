"""免费把两张静态图做成 10 秒动态视频：镜头推拉、下雨、雾、霓虹闪烁、闪电、颗粒，再配合成的雨声和雷声。
用法：python animate.py 小巷图 天台图 输出.mp4
全部在本机用 numpy + Pillow + ffmpeg 完成，不调用任何付费接口。
"""
import subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, FPS, SECONDS = 720, 1280, 24, 10
CUT, FADE = 5.0, 0.5                      # 第 5 秒换场，交叉淡化 0.5 秒
FLASHES = [6.4, 6.55, 8.6]                # 闪电时刻（秒）
rng = np.random.default_rng(7)

def load(path):
    im = Image.open(path).convert("RGB")
    s = max(W / im.width, H / im.height) * 1.25   # 留 25% 余量给镜头运动
    return im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)

def camera(im, zoom, cx, cy, shake):
    """从大图里裁出一块再缩到输出尺寸。zoom 越大画面越近；cx cy 是 0~1 的取景中心。"""
    cw, ch = W * 1.25 / zoom, H * 1.25 / zoom
    x = (im.width - cw) * cx + shake[0]; y = (im.height - ch) * cy + shake[1]
    x = min(max(x, 0), im.width - cw); y = min(max(y, 0), im.height - ch)
    return np.asarray(im.resize((W, H), Image.BICUBIC, box=(x, y, x + cw, y + ch)), dtype=np.float32)

# 雨：一批固定的雨滴，每帧往下掉，掉出画面就从上面重来
N = 420
drops = np.stack([rng.uniform(0, W, N), rng.uniform(0, H, N), rng.uniform(28, 46, N), rng.uniform(14, 40, N)], 1)
def rain_layer():
    layer = Image.new("L", (W, H), 0); d = ImageDraw.Draw(layer)
    for x, y, v, ln in drops:
        d.line([x, y, x - ln * 0.18, y - ln], fill=int(90 + v * 3), width=1)
    drops[:, 1] += drops[:, 2]; drops[:, 0] += drops[:, 2] * 0.18
    out = drops[:, 1] > H + 40
    drops[out, 1] = rng.uniform(-60, 0, out.sum()); drops[out, 0] = rng.uniform(0, W + 80, out.sum())
    return np.asarray(layer.filter(ImageFilter.GaussianBlur(0.6)), dtype=np.float32)

# 雾：一张模糊的噪声大图，横向慢慢滚动，只加在画面下半部分
fog_src = Image.fromarray((rng.random((40, 90)) * 255).astype(np.uint8)).resize((W * 3, H // 2), Image.BICUBIC).filter(ImageFilter.GaussianBlur(30))
fog_src = np.asarray(fog_src, dtype=np.float32) / 255
fog_fall = np.linspace(0, 1, H // 2, dtype=np.float32)[:, None] ** 1.5
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
vignette = (1 - 0.45 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2).clip(0, 1.4))[..., None]
sky = (1 - yy / (H * 0.6)).clip(0, 1)[..., None]            # 越靠上越亮，闪电用

def flash_at(t):
    return sum(np.exp(-(t - f) * 9) for f in FLASHES if t >= f)

def effects(frame, t, scene):
    r, g, b = frame[..., 0], frame[..., 1], frame[..., 2]
    # 霓虹和暖色灯光忽明忽暗
    warm = ((r > 135) & (r > b * 1.25)).astype(np.float32)[..., None]
    flick = 0.5 + 0.5 * np.sin(t * 23) * np.sin(t * 7.3) + (0.6 if int(t * 12) % 9 == 0 else 0)
    frame = frame + warm * flick * np.array([34, 16, 6], np.float32)
    # 雾
    off = int(t * 26) % (W * 2)
    fog = fog_src[:, off:off + W] * fog_fall * (58 if scene == 0 else 34)
    frame[H // 2:] += fog[..., None] * np.array([0.85, 1.0, 1.1], np.float32)
    # 闪电：只在天台那场
    if scene == 1:
        f = flash_at(t)
        frame = frame * (1 + 0.5 * f) + sky * f * np.array([120, 140, 190], np.float32)
    return frame

def render(i, im_a, im_b):
    t = i / FPS
    shake = (np.sin(t * 5.1) * 2.2 + np.sin(t * 13) * 0.8, np.cos(t * 4.3) * 2.6)
    def scene_a():   # 小巷：慢慢推近人物上半身
        p = t / (CUT + FADE)
        return effects(camera(im_a, 1.0 + 0.2 * p, 0.5, 0.5 - 0.22 * p, shake), t, 0)
    def scene_b():   # 天台：从人物背影慢慢上摇到城市和天空，同时略微拉远
        p = (t - CUT + FADE) / (SECONDS - CUT + FADE)
        return effects(camera(im_b, 1.2 - 0.18 * p, 0.5, 0.85 - 0.6 * p, shake), t, 1)
    if t < CUT - FADE: frame = scene_a()
    elif t < CUT + FADE:
        k = (t - (CUT - FADE)) / (2 * FADE); frame = scene_a() * (1 - k) + scene_b() * k
    else: frame = scene_b()
    frame = frame + rain_layer()[..., None] * 0.34 * np.array([0.8, 0.9, 1.0], np.float32)
    frame = frame * vignette + rng.normal(0, 5.5, (H, W, 1)).astype(np.float32)
    if t < 0.6: frame *= t / 0.6                     # 开头从黑淡入
    if t > SECONDS - 0.5: frame *= (SECONDS - t) / 0.5
    return frame.clip(0, 255).astype(np.uint8)

def make_audio(path, sr=44100):
    n = sr * SECONDS; t = np.arange(n) / sr
    noise = rng.normal(0, 1, n)
    rain = noise - np.convolve(noise, np.ones(24) / 24, "same")          # 去掉低频，像雨打地面
    rain = rain * (0.20 + 0.03 * np.sin(t * 0.9))
    hum = np.convolve(rng.normal(0, 1, n), np.ones(900) / 900, "same") * 3.2   # 城市低鸣
    thunder = np.zeros(n)
    for f in (FLASHES[0], FLASHES[2]):
        s = int((f + 0.35) * sr); m = n - s
        if m > 0:
            env = np.exp(-np.arange(m) / (sr * 1.1)) * np.minimum(1, np.arange(m) / (sr * 0.05))
            rumble = np.convolve(rng.normal(0, 1, m), np.ones(500) / 500, "same") * 16
            thunder[s:] += rumble * env
    a = rain + hum + thunder
    a *= np.minimum(1, t / 0.6) * np.minimum(1, (SECONDS - t) / 0.5)
    a = (a / max(1e-9, np.abs(a).max()) * 0.85 * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(a.tobytes())

def main():
    alley, rooftop, out = sys.argv[1:4]
    im_a, im_b = load(alley), load(rooftop)
    work = Path(out).with_suffix(""); work.mkdir(exist_ok=True)
    make_audio(work / "audio.wav")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", str(work / "audio.wav"), "-c:v", "libx264", "-crf", "23",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", out], stdin=subprocess.PIPE)
    for i in range(FPS * SECONDS):
        ff.stdin.write(render(i, im_a, im_b).tobytes())
    ff.stdin.close(); ff.wait(); print("done", out)

main()
