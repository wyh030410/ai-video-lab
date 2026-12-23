import sys, json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 'F:/trans/digital-human/scripts')
import dh_common as c
ROOT = Path(__file__).resolve().parent
WHO = {
 'f2': ('女2', "the woman", "her", "long straight black hair with wispy see-through bangs, light dewy makeup and small silver hoop earrings",
        "She wears a cropped cream knit cardigan over a fitted white top. ",
        "She is about 22, 165 cm, slim with natural proportions. High-waisted light-blue straight jeans and white sneakers. "),
 'm2': ('男2', "the man", "his", "ash-brown two-block hair with a soft middle part and a thin silver chain necklace",
        "He wears a loose white shirt open over a white t-shirt. ",
        "He is about 24, 180 cm, slim and lean with natural proportions. Loose black trousers and white sneakers. "),
 'f3': ('女3', "the woman", "her", "chestnut-brown hair cut in a blunt bob that ends just above the shoulders at collarbone level (short bob, the hair must not reach past the shoulders, no long hair), deep brown eyes and delicate small gold earrings",
        "She wears a fitted navy fine-knit crew-neck top with three-quarter sleeves. ",
        "She is about 30, 170 cm, slim and elegant with natural adult proportions. High-waisted cream tailored trousers and tan leather loafers. "),
 'f4': ('女4', "the woman", "her", "long dark-brown hair in loose soft waves with a side part and no bangs, light natural makeup with a muted rose lip and tiny gold stud earrings",
        "She wears a fitted light-grey ribbed knit crew-neck top with long sleeves. ",
        "She is about 23, 166 cm, slim with natural proportions. High-waisted black straight trousers and white sneakers. "),
}
END ="Plain light-grey seamless studio background, even soft neutral light, photorealistic, sharp focus, real skin texture with pores. One image, no text, no logo, no watermark, no extra people."
HEAD = "Head-and-shoulders portrait, 85mm lens, eye level, relaxed neutral expression, lips closed. "
def job(args):
    key, k = args
    name, noun, poss, look, top, body = WHO[key]
    D = ROOT / name / 'sheets'
    c.OUT, c.RUNS, c.BILL = D, D / 'runs', D / 'bill.md'
    dest = D / f'{k}.jpg'
    if dest.exists(): print('exists', key, k); return
    same = (f"Image 1 is a close-up of {noun}'s face and image 2 is the original photo. Keep recognizably the same individual: copy the exact facial geometry from image 1, "
            f"including face shape, eyes, brows, nose and lips, with {look}. Do not beautify, do not smooth the skin, do not change the features. " + top)
    P = {
     'front': ("1920x2560", HEAD + "Straight front view, head level, looking into the camera. "),
     'three': ("1920x2560", HEAD + "Three-quarter view turned about 40 degrees, eyes looking where the face points. "),
     'side': ("1920x2560", HEAD + "Strict 90-degree side profile facing right, only one eye visible. "),
     'body': ("3840x2160", "Character turnaround sheet, three full-body standing views side by side at the same scale, head to shoes, arms relaxed: LEFT front view, MIDDLE strict side profile facing right, RIGHT back view. " + body),
    }
    size, t = P[k]
    face = c.sfs_public_url(D / 'ref_face.jpg', f'{key}/ref_face.jpg')
    full = c.sfs_public_url(D.parent / 'ref.jpg', f'{key}/ref.jpg')
    r = c.monid_run(f'{key}-{k}-seedream-5.5', 'bytedance', '/v1/image/seedream-5.5',
        {"prompt": t + same + END, "size": size, "image": [face, full], "output_format": "jpeg", "watermark": False}, wait=120)
    u = r['output']['data'][0]['url']; c.download(u, dest)
    (D / f'{k}.json').write_text(json.dumps({"runId": r['runId'], "original_url": u, "expires": c.url_expiry(u)}, indent=1), encoding='utf-8')
if __name__ == '__main__':
    for key in (sys.argv[1:] or WHO):
        with ThreadPoolExecutor(4) as ex: list(ex.map(job, [(key, k) for k in ('front','three','side','body')]))
