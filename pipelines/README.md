# 脚本

## 文件

| 文件 | 作用 | 要不要花钱 |
|---|---|---|
| [`make_candidates.py`](make_candidates.py) | 第一步：出一批候选面孔 | 每张约 $0.09 |
| [`make_sheets.py`](make_sheets.py) | 第二步：给选定的角色出定妆照 | 每张约 $0.095 |
| [`burn_captions.py`](burn_captions.py) | 后期：把钩子文字和字幕压进视频，直接出成片 | 免费 |
| [`make_jianying_draft.py`](make_jianying_draft.py) | 后期：加钩子文字和字幕，生成剪映草稿（可手动微调） | 免费 |
| [`cast.py`](cast.py) | 数据：候选人的外貌描述、已选定角色的特征 | |
| [`seedream.py`](seedream.py) | 公共部分：调用 Seedream、下载、记账、跳过已有文件、试跑 | |

想加新候选或新角色，只改 `cast.py`。

## 第一步：出候选面孔

```bash
python make_candidates.py kpop --dry-run   # 只打印提示词，不花钱
python make_candidates.py kpop             # 韩系男女各两个
python make_candidates.py west             # 三十岁左右的欧美女性三个
```

- 用 Seedream 5.0-pro 文生图，竖屏 1600x2848。
- 同一批用同一个拍摄模板（手机随手拍、街景、真实皮肤质感），只换外貌描述，这样几个人可以公平比较。
- 每段提示词都写明"原创虚构人物，不像任何真实明星"。
- 图片存到 `output/candidates/<批次>/`（不进仓库）。挑中的那张复制为 `characters/<角色>/ref.jpg`。

## 第二步：出定妆照

```bash
python make_sheets.py 女3 --dry-run
python make_sheets.py 女3
python make_sheets.py 女2 男2      # 一次做多个
```

运行前要在角色文件夹里放好两张参考图：

| 文件 | 内容 |
|---|---|
| `characters/<角色>/ref.jpg` | 选定的候选原图 |
| `characters/<角色>/sheets/ref_face.jpg` | 从原图裁出的脸部特写 |

- 用 Seedream 5.5，把上面两张图一起作为参考输入，要求"保持同一个人，不美化、不磨皮"。
- 一次出四张：`front`（正脸）、`three`（45 度）、`side`（侧脸）、`body`（全身三视图）。
- 已经存在的图会跳过，所以某一张不满意时，删掉它再跑一次就只重做那一张。
- 检查没问题后，复制成角色文件夹里的正式文件，并把特征写进 `bible.md`。

女1 和男1 是更早做的，用的是一次性脚本，不在 `cast.py` 里。

### 用 MiniMax 出定妆照（Seedream 没额度时的替代）

女4 的第一版定妆照是用 MiniMax H3 图片模型做的（后来换成了 Seedream 版）。提示词和上面完全一样（用 `--dry-run` 打印出来），两张参考图用 `--image` 传入：

```bash
mmx image generate --model MiniMax-H3-Image \
  --prompt "$(python make_sheets.py 女4 --dry-run 里对应视角的提示词)" \
  --image ../characters/女4/sheets/ref_face.jpg --image ../characters/女4/ref.jpg \
  --size 1920x2560 --out ../characters/女4/sheets/front.jpg
```

每张约 $0.045。和原图对比，脸、发型、衣服都保持住了。

## 生成视频（MiniMax H3）

```bash
mmx video generate --model MiniMax-H3 \
  --prompt "$(cat ../prompts/004-street-interview.txt)" \
  --reference-image ../characters/男1/sheet_body.jpg \
  --reference-image ../characters/女1/sheet_body.jpg \
  --duration 15 --resolution 768P --ratio 9:16 \
  --download ../samples/004-street-interview.mp4
```

768P 每秒 $0.08，单条最长 15 秒。提示词的格式见 [prompts](../prompts/) 里的例子。

## 后期一：自动转写台词

```bash
ffmpeg -i 视频.mp4 -vn -ac 1 -ar 16000 audio.mp3
mmx speech transcribe --file audio.mp3 --response-format srt > 字幕.srt
```

转写出来的字幕要人工看一遍，常见的两个问题：

- **断句断错**：一句话被切成两条，或者两个人的话并成一条。按意思重新合并。
- **只给一整段时间**：短视频有时所有台词并成一条。用静音检测找出每句话的起止，再手动拆开：
  ```bash
  ffmpeg -i audio.mp3 -af "silencedetect=noise=-32dB:d=0.35" -f null -
  ```

## 后期二：自动压字幕出成片

```bash
python burn_captions.py 视频.mp4 成片.mp4 --hook "cafe sizes are getting out of hand" --srt 字幕.srt
```

| 参数 | 含义 | 默认 |
|---|---|---|
| `--hook` | 开头的钩子文字，在画面上方 | 不加 |
| `--hook-seconds` | 钩子文字显示多久 | 3.5 秒 |
| `--srt` | 字幕文件，显示在画面中下部 | 不加 |

- 白字黑边加粗，字号和位置按画面高度自动缩放。
- 字幕放在中下部而不是最底下，避开 TikTok 界面底部的按钮和文案。
- 全自动，直接输出可发布的 mp4。

## 后期三：自动生成剪映草稿

想手动改字体、位置或加特效时，用这个代替上面的直出。

```bash
python make_jianying_draft.py 成片.mp4 --hook "POV: your first time at a fancy cafe"
python make_jianying_draft.py 成片.mp4 --hook "..." --srt 字幕.srt --hook-seconds 3
```

| 参数 | 含义 | 默认 |
|---|---|---|
| `--hook` | 开头的钩子文字，白字黑边加粗，在画面上方 | 不加 |
| `--hook-seconds` | 钩子文字显示多久 | 3.5 秒 |
| `--srt` | 字幕文件，显示在画面下方 | 不加 |
| `--vectcut` | VectCutAPI 的安装位置 | 环境变量 `VECTCUT_HOME` |
| `--drafts` | 剪映的草稿文件夹 | 剪映的默认位置 |

- 草稿会出现在剪映首页的草稿列表里，检查后手动点导出。**导出这一步不是自动的。**
- 全程在本机运行，不上传任何文件。
- 已验证：剪映专业版 7.7.0 能正常打开生成的草稿。

踩过的坑：VectCutAPI 加字幕时如果不指定字体会报错（`font_type` 变量未赋值）。本机副本里在 `pyJianYingDraft/script_file.py` 的 `if font:` 前面加了一行 `font_type = None` 修掉了。

## 依赖的外部工具

| 工具 | 用途 | 说明 |
|---|---|---|
| Monid 命令行 + `dh_common` 模块 | 调用 Seedream、下载图片、记录花费 | `dh_common` 是本机另一个项目里的模块，不在本仓库。位置用环境变量 `DH_COMMON_DIR` 指定 |
| `mmx`（MiniMax 命令行） | 生成视频、语音转写 | |
| [VectCutAPI](https://github.com/sun-guannan/VectCutAPI) | 生成剪映草稿 | 开源，Apache-2.0。用它自带的 Python 环境运行 `make_jianying_draft.py` |
| ffmpeg / ffprobe | 读取视频信息、抽帧 | 需要在 PATH 里 |
| [muse-swap](https://github.com/suoha888/muse-swap) | 把现成视频拆成换角分镜方案 | 开源 |

密钥由各个工具自己保存在本机，脚本和仓库里都没有。
