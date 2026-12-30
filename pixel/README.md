# 模块一：高质量像素风

暗黑都市里的方块 3D 短片。人物和场景由小方块构成，但光影、雨、反光按写实电影的方式处理。

## 风格是怎么定下来的

| 轮次 | 样图 | 结论 |
|---|---|---|
| 1 | [明亮卡通版](style-tests/01-bright-rejected.jpg) | 否决：太亮、太卡通、太粗糙 |
| 2 | [暗黑都市版](style-tests/02-dark-city.jpg) | 方向对了，但人物头太大 |
| 3 | [正常比例版](style-tests/03-normal-proportions-approved.jpg) | **通过**：小巷和天台两张，人物约八头身 |

## 固定画风描述

每次出图和出视频都逐字复用下面两段，只换场景和动作，这样画面才统一。

人物比例：

```
The character has realistic adult human proportions like a graphic-novel hero: about eight heads tall, a small normal-sized head, long legs, broad shoulders and a lean athletic build. Not chibi, not a toy figure, no oversized head, no stubby limbs. His whole body, face and clothes are built from many small fine voxel cubes so the blocky surface is visible but the silhouette and anatomy are those of a real man.
```

氛围和画质：

```
Dark gritty noir city at night, heavy rain, wet asphalt with realistic reflections, cold blue-teal shadows with small warm orange and red neon accents, volumetric fog, steam from vents, hard dramatic comic-book lighting with deep black shadows and strong rim light, physically based realistic rendering, cinematic film look with film grain, desaturated moody colors, extremely high detail. Serious tone, not cute, not cartoon, not bright. Original character not from any existing game, film or comic, no logo, no symbol on the chest, no mask, no cape, no text, no watermark, no user interface.
```

规则：

- 原创角色。不使用任何现成游戏、电影、漫画里的角色、标志、面具和披风。
- 夜晚、下雨、冷蓝色调加少量橙红霓虹。不要明亮、可爱、卡通。
- 人物正常成人比例，不做大头。

## 制作流程

```
① 出图（Seedream，每张约 $0.09）
      ↓  选一张做第一帧
② 生成动态（MiniMax H3，图生视频，每 10 秒约 $0.8）
      ↓  长片按 10 秒一场拆开，上一场的最后一帧做下一场的第一帧
③ 拼接、加钩子文字和字幕（ffmpeg，免费）
```

费用规则：出图只用 Seedream；视频只用 MiniMax，不用 Seedance。每次花钱前先报价。

## 现有内容

| 编号 | 内容 | 文件 | 花费 | 状态 |
|---|---|---|---|---|
| 000 | 免费动态测试：两张静态图加镜头推拉、雨、雾、闪电、合成雨声 | [视频](samples/000-free-motion-test.mp4)、[脚本](tools/animate.py) | $0（底图 $0.18） | 人物不会动，只适合做氛围镜头 |
| 001 | 小巷走动：侦探走过来、看表、转头、走进巷子 | [视频](samples/001-alley-walk.mp4)、[提示词](prompts/001-alley-walk.txt) | 约 $0.80 | 已生成，动作按分镜出现 |
| 002 | 《走错巷子》30 秒剧情片，3 场 | [剧本](scripts/002-wrong-alley.md) | 预计再花约 $1.60 | 剧本已写，第 1 场就是 001，后两场未生成 |
| 003 | 《雪屋逃生》43 秒剧情片：木屋 → 冰窟 → 游戏室，三层空间越逃越安全，带台词 | [成片](samples/003-cabin-escape.mp4)、[分镜、结果和废案](scripts/003-cabin-escape.md)、[提示词](prompts/003-cabin-escape/)、[废案视频](drafts/003-cabin-escape/) | 约 $19（含四版废案；最终用到的约 $4） | 第 5 版为最终结果，声音未逐句核对 |

## 复盘

- **001**：人物、风衣、比例和小巷前后一致，四个动作都出现了。没核对的：声音没有人听过；人物动起来后表面的方块质感保留了多少，没有放大确认。
- **000**：用代码给静态图加动态是免费的，但人物本身不动，和图片差别不大，不能当正片用。可以用来做片头或转场。

## 待补

发布链接和播放数据。
