# 生成脚本

## 文件

| 文件 | 作用 |
|---|---|
| `make_candidates_kpop.py` | 出韩系候选图。每个候选一段外貌描述，套同一个拍摄模板 |
| `make_candidates_west.py` | 出欧美女性候选图 |
| `make_sheets.py` | 选定之后出定妆照：正脸、45 度、侧脸、全身三视图 |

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

## 说明

- 脚本通过 Monid 命令行调用 Seedream，依赖一个本地公共模块 `dh_common`（负责调用接口、下载图片、记账），该模块不在本仓库。
- 密钥只放在本机的配置文件里，脚本和仓库里都没有。
