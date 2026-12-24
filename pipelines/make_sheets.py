"""第二步：给选定的角色出定妆照（正脸、45 度、侧脸、全身三视图）。

  python make_sheets.py 女3            # 只做女3
  python make_sheets.py 女2 男2        # 做多个
  python make_sheets.py 女3 --dry-run  # 只看提示词，不花钱

运行前，角色文件夹里要先放好两张参考图：
  characters/<角色>/ref.jpg             选定的那张候选原图
  characters/<角色>/sheets/ref_face.jpg 从原图裁出来的脸部特写

四张图存到 characters/<角色>/sheets/，每张约 $0.095。
挑好之后再复制成角色文件夹里的 face_front.jpg 等正式文件。
角色特征在 cast.py 里改。
"""
import argparse

import seedream
from cast import CHARACTERS

# 四张图共用的结尾：纯色棚拍背景，保证能当参考图用
STUDIO = ("Plain light-grey seamless studio background, even soft neutral light, photorealistic, "
          "sharp focus, real skin texture with pores. One image, no text, no logo, no watermark, no extra people.")

HEADSHOT = "Head-and-shoulders portrait, 85mm lens, eye level, relaxed neutral expression, lips closed. "

# 每个视角：文件名 → (尺寸, 构图描述, 是否需要全身信息)
VIEWS = {
    "front": (seedream.PORTRAIT_3_4, HEADSHOT + "Straight front view, head level, looking into the camera. ", False),
    "three": (seedream.PORTRAIT_3_4, HEADSHOT + "Three-quarter view turned about 40 degrees, eyes looking where the face points. ", False),
    "side": (seedream.PORTRAIT_3_4, HEADSHOT + "Strict 90-degree side profile facing right, only one eye visible. ", False),
    "body": (seedream.LANDSCAPE_16_9,
             "Character turnaround sheet, three full-body standing views side by side at the same scale, "
             "head to shoes, arms relaxed: LEFT front view, MIDDLE strict side profile facing right, RIGHT back view. ", True),
}


def build_prompt(character, view):
    """提示词 = 构图 +（全身信息）+ "保持同一个人"的要求 + 上衣 + 棚拍背景。"""
    _, framing, needs_body = VIEWS[view]
    keep_identity = (
        f"Image 1 is a close-up of {character.noun}'s face and image 2 is the original photo. "
        "Keep recognizably the same individual: copy the exact facial geometry from image 1, "
        f"including face shape, eyes, brows, nose and lips, with {character.look}. "
        "Do not beautify, do not smooth the skin, do not change the features. "
    )
    body = character.body if needs_body else ""
    return framing + body + keep_identity + character.top + STUDIO


def upload_references(name, dry_run):
    """每个角色只上传一次参考图。几张图同时上传会互相串图，所以放在并行之前做。"""
    if dry_run:
        return ["<脸部特写>", "<原图>"]
    character = CHARACTERS[name]
    folder = seedream.CHARACTERS_DIR / name
    return [
        seedream.upload_reference(folder / "sheets" / "ref_face.jpg", f"{character.key}/ref_face.jpg"),
        seedream.upload_reference(folder / "ref.jpg", f"{character.key}/ref.jpg"),
    ]


def make_view(name, view, references, dry_run):
    character = CHARACTERS[name]
    folder = seedream.CHARACTERS_DIR / name
    seedream.generate(
        label=f"{character.key}-{view}-seedream-5.5",
        endpoint=seedream.IMAGE_TO_IMAGE,
        prompt=build_prompt(character, view),
        size=VIEWS[view][0],
        dest=folder / "sheets" / f"{view}.jpg",
        reference_images=references,
        dry_run=dry_run,
    )


def main():
    parser = argparse.ArgumentParser(description="用 Seedream 给角色出定妆照")
    parser.add_argument("names", nargs="+", choices=CHARACTERS, metavar="角色", help="、".join(CHARACTERS))
    parser.add_argument("--dry-run", action="store_true", help="只打印提示词，不生成")
    args = parser.parse_args()

    for name in args.names:
        references = upload_references(name, args.dry_run)
        seedream.run_in_parallel(
            [lambda view=view: make_view(name, view, references, args.dry_run) for view in VIEWS]
        )


if __name__ == "__main__":
    main()
