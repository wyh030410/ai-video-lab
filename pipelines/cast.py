"""角色数据：候选人的外貌描述，和已选定角色的定妆照设定。

想加新候选或新角色，只改这个文件，不用动出图脚本。
描述用英文写，因为 Seedream 对英文提示词更稳。
"""
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# 一、候选批次：每批用同一个拍摄模板，只换外貌描述，方便横向比较
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class CandidateSet:
    label_prefix: str   # 花费记录里的前缀
    intro: str          # 拍摄方式 + "原创人物"声明，放在外貌描述前面
    style: str          # 这一批共同的气质、场景和画质要求，放在外貌描述后面
    looks: dict         # 候选编号 → 这个人的外貌描述


_NO_TEXT = ("Normal lens, no wide-angle distortion. No text, no readable signs, no logo, "
            "no watermark, no other people in focus.")

CANDIDATE_SETS = {
    # 韩系男女各两个
    "kpop": CandidateSet(
        label_prefix="kpop",
        intro=("Vertical 9:16 candid photo, framed from the waist up, taken by a friend on a phone. "
               "An original fictional person who does not resemble any real idol, singer, actor or public figure: "),
        style=(". K-pop idol off-duty look: slim, stylish and polished but believable as a real person, "
               "relaxed natural pose, a small calm smile, looking into the lens. "
               "Real skin with fine texture and pores, no heavy retouching, no plastic doll look, no exaggerated features. "
               "Location: a quiet Seoul side street in soft overcast daylight, cafes softly out of focus behind, "
               "neutral natural colors. " + _NO_TEXT),
        looks={
            "f1": "a 22-year-old Korean woman with a small oval face, soft straight brows, large gentle double-lidded eyes, long straight black hair with wispy see-through bangs, light dewy Korean makeup with gradient coral lips; wearing a cropped cream knit cardigan over a white top and small silver hoop earrings",
            "f2": "a 23-year-old Korean woman with a heart-shaped face, sharp elegant cat-like eyes, a high nose bridge, shoulder-length ash-brown layered hair with curtain bangs, clean glowing makeup with soft rose lips; wearing an oversized black leather jacket over a white cropped tee and a thin silver necklace",
            "m1": "a 23-year-old Korean man with a slim V-shaped face, clear fair skin, soft monolid eyes, straight brows, black comma-style hair with a side part falling over the forehead, very light natural grooming; wearing an oversized light-grey hoodie under a black bomber jacket and one small silver earring",
            "m2": "a 24-year-old Korean man with a defined jawline, double-lidded bright eyes, a straight nose, ash-brown two-block hair with a soft middle part, clean natural skin; wearing a loose white shirt over a white tee with a thin silver chain",
        },
    ),
    # 三十岁左右的欧美女性三个
    "west": CandidateSet(
        label_prefix="westf30",
        intro=("Vertical 9:16 candid photo, framed from the waist up, taken by a friend on a phone. "
               "An original fictional person who does not resemble any real model, actress, singer or public figure: "),
        style=(". She is strikingly, memorably beautiful in a natural way, with harmonious symmetrical features "
               "and a slim, fit, feminine figure, a mature, elegant, confident woman clearly around thirty years old, "
               "not a teenager or a girl in her early twenties, with a calm self-assured presence. "
               "Relaxed natural pose, a soft confident smile, looking into the lens. "
               "Minimal natural makeup. Real skin with visible fine texture and pores, tiny natural imperfections, "
               "no heavy retouching, no beauty filter, no plastic doll look, no exaggerated features. "
               "Location: a sunny European city street in soft late-afternoon light, cafe terraces softly out of focus behind, "
               "natural colors. " + _NO_TEXT),
        looks={
            "w1": "a 30-year-old woman of Northern European descent with shoulder-length honey-blonde hair in loose polished waves, blue-grey eyes, high cheekbones, a straight slim nose and full natural lips; wearing a fitted ivory silk blouse with the top button open and a thin gold necklace",
            "w2": "a 31-year-old woman of Southern European descent with long dark-brown glossy hair parted in the middle, warm hazel-green eyes, defined dark brows, sculpted cheekbones, full lips and light olive skin; wearing a fitted black square-neck top under a tailored camel blazer and small gold hoop earrings",
            "w3": "a 30-year-old woman of French descent with chestnut-brown hair in a long soft bob with light face-framing layers, deep brown eyes, a refined oval face, elegant brows and a gentle full-lipped smile; wearing a fitted navy knit top and delicate gold earrings",
        },
    ),
}


# ---------------------------------------------------------------------------
# 二、已选定的角色：出定妆照时要写死的特征
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Character:
    key: str        # 英文短名，用在花费记录和临时存储里
    noun: str       # "the woman" / "the man"
    look: str       # 发型、妆容、配饰：四张图都要保持
    top: str        # 上衣：脸部照也会拍到
    body: str       # 年龄、身高、体型、下装和鞋：只有全身照用


# 女1 和 男1 是更早做的，用的是各自的一次性脚本，不在这张表里。
CHARACTERS = {
    "女2": Character(
        key="f2", noun="the woman",
        look="long straight black hair with wispy see-through bangs, light dewy makeup and small silver hoop earrings",
        top="She wears a cropped cream knit cardigan over a fitted white top. ",
        body="She is about 22, 165 cm, slim with natural proportions. High-waisted light-blue straight jeans and white sneakers. ",
    ),
    "男2": Character(
        key="m2", noun="the man",
        look="ash-brown two-block hair with a soft middle part and a thin silver chain necklace",
        top="He wears a loose white shirt open over a white t-shirt. ",
        body="He is about 24, 180 cm, slim and lean with natural proportions. Loose black trousers and white sneakers. ",
    ),
    "女3": Character(
        key="f3", noun="the woman",
        # 必须把"不过肩"写死，否则会生成长发
        look="chestnut-brown hair cut in a blunt bob that ends just above the shoulders at collarbone level (short bob, the hair must not reach past the shoulders, no long hair), deep brown eyes and delicate small gold earrings",
        top="She wears a fitted navy fine-knit crew-neck top with three-quarter sleeves. ",
        body="She is about 30, 170 cm, slim and elegant with natural adult proportions. High-waisted cream tailored trousers and tan leather loafers. ",
    ),
    # 女4 的定妆照是用 MiniMax H3 图片模型做的（提示词相同），见 pipelines/README.md
    "女4": Character(
        key="f4", noun="the woman",
        look="long dark-brown hair in loose soft waves with a side part and no bangs, light natural makeup with a muted rose lip and tiny gold stud earrings",
        top="She wears a fitted light-grey ribbed knit crew-neck top with long sleeves. ",
        body="She is about 23, 166 cm, slim with natural proportions. High-waisted black straight trousers and white sneakers. ",
    ),
}
