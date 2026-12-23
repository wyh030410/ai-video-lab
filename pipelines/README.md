# 生成脚本

## 文件

| 文件 | 作用 |
|---|---|
| `make_candidates_kpop.py` | 出韩系候选图。每个候选一段外貌描述，套同一个拍摄模板 |
| `make_candidates_west.py` | 出欧美女性候选图 |
| `make_sheets.py` | 选定之后出定妆照：正脸、45 度、侧脸、全身三视图 |
| `make_jianying_draft.py` | 后期：给成片加开头钩子文字和字幕，生成剪映草稿 |

## 流程

1. **出候选**：Seedream 5.0-pro 文生图，竖屏 1600x2848，每张约 $0.09。一次出 3 到 4 个不同长相。
2. **选人**：挑一张作为 `ref.jpg`，再裁出脸部特写。
3. **出定妆照**：Seedream 5.5，把脸部特写和原图一起作为参考图输入，要求"保持同一个人，不美化、不磨皮"。
4. **写设定**：把发型、服装、注意事项写进角色文件夹的 `bible.md`。

## 生成视频的命令（MiniMax H3）

```bash
mmx video generate --model MiniMax-H3 \
  --prompt "$(cat prompts/004-street-interview.txt)" \
  --reference-image characters/男1/sheet_body.jpg \
  --reference-image characters/女1/sheet_body.jpg \
  --duration 15 --resolution 768P --ratio 9:16 \
  --download samples/004-street-interview.mp4
```

768P 每秒 $0.08，单条最长 15 秒。

## 后期：自动生成剪映草稿

用开源项目 [VectCutAPI](https://github.com/sun-guannan/VectCutAPI)（Apache-2.0）在本机生成剪映草稿，不上传任何文件。

```bash
python make_jianying_draft.py 成片.mp4 --hook "POV: your first time at a fancy cafe" --srt 字幕.srt
```

- 钩子文字：白字黑边加粗，放在画面上方，默认显示前 3.5 秒。
- 字幕：读取 srt 文件，放在画面下方。
- 草稿出现在剪映首页的草稿列表里，检查后手动点导出。导出这一步不是自动的。

已验证：在剪映专业版 7.7.0 上能正常打开生成的草稿。

踩过的坑：VectCutAPI 加字幕时如果不指定字体会报错（`font_type` 变量未赋值）。本机的副本里在 `pyJianYingDraft/script_file.py` 的 `if font:` 前面加了一行 `font_type = None` 修掉了。

## 说明

- 脚本通过 Monid 命令行调用 Seedream，依赖一个本地公共模块 `dh_common`（负责调用接口、下载图片、记账），该模块不在本仓库。
- 密钥只放在本机的配置文件里，脚本和仓库里都没有。
