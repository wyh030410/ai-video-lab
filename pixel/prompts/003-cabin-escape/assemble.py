"""把四段拼成一条：压掉卡顿的几小段（加速），切点加下滑声，游戏室音乐硬切。"""
import subprocess
# 每段：[(开始, 结束, 速度), ...]
PLAN = [
    ("s1.mp4", [(0, 2.4, 1), (2.4, 4.2, 2.0), (4.2, 5.5, 1), (5.5, 6.5, 1.6), (6.5, 10.0, 1)]),
    ("s2.mp4", [(0.3, 7.4, 1), (7.4, 8.5, 3.0), (8.5, 10.1, 1)]),
    ("s3.mp4", [(0.2, 15.0, 1)]),
    ("s4.mp4", [(0, 10.1, 1)]),
]
f, vs, as_, t, cuts, k = [], [], [], 0.0, [], 0
for i, (_, parts) in enumerate(PLAN):
    for a, b, sp in parts:
        f.append(f"[{i}:v]trim={a}:{b},setpts=(PTS-STARTPTS)/{sp}[v{k}]")
        f.append(f"[{i}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=44100" + (f",atempo={sp}" if sp != 1 else "") + ",afade=t=in:d=0.03[a{k}]".replace("{k}", str(k)))
        vs.append(f"[v{k}]"); as_.append(f"[a{k}]"); t += (b - a) / sp; k += 1
    cuts.append(t)
total = t
f.append("".join(vs) + f"concat=n={k}:v=1:a=0,fade=t=out:st={total-0.5:.2f}:d=0.5[v]")
f.append("".join(as_) + f"concat=n={k}:v=0:a=1,afade=t=out:st={total-0.6:.2f}:d=0.6[am]")
f.append("[4:a]highpass=f=300,lowpass=f=2500,afade=t=in:d=0.5,afade=t=out:st=0.5:d=0.5,volume=0.9,asplit=2[w1][w2]")
f.append(f"[w1]adelay={int((cuts[1]-0.5)*1000)}:all=1[w1d];[w2]adelay={int((cuts[2]-0.5)*1000)}:all=1[w2d]")
f.append("[am][w1d][w2d]amix=inputs=3:normalize=0:duration=first[a]")
cmd = ["ffmpeg", "-y", "-loglevel", "error"]
for name, _ in PLAN: cmd += ["-i", name]
cmd += ["-f", "lavfi", "-t", "1.0", "-i", "anoisesrc=color=pink:amplitude=0.5:sample_rate=44100", "-filter_complex", ";".join(f),
        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "20", "-preset", "slow", "-pix_fmt", "yuv420p", "-r", "24",
        "-c:a", "aac", "-b:a", "160k", "cabin-escape-v5.mp4"]
subprocess.run(cmd, check=True)
print("cuts", [round(c, 2) for c in cuts])
