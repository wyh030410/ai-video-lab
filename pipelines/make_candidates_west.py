import sys, json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 'F:/trans/digital-human/scripts')
import dh_common as c
D = Path(__file__).resolve().parent
c.OUT, c.RUNS, c.BILL = D, D / 'runs', D / 'bill.md'
P = {
 'w1': "a 30-year-old woman of Northern European descent with shoulder-length honey-blonde hair in loose polished waves, blue-grey eyes, high cheekbones, a straight slim nose and full natural lips; wearing a fitted ivory silk blouse with the top button open and a thin gold necklace",
 'w2': "a 31-year-old woman of Southern European descent with long dark-brown glossy hair parted in the middle, warm hazel-green eyes, defined dark brows, sculpted cheekbones, full lips and light olive skin; wearing a fitted black square-neck top under a tailored camel blazer and small gold hoop earrings",
 'w3': "a 30-year-old woman of French descent with chestnut-brown hair in a long soft bob with light face-framing layers, deep brown eyes, a refined oval face, elegant brows and a gentle full-lipped smile; wearing a fitted navy knit top and delicate gold earrings",
}
def prompt(f):
    return ("Vertical 9:16 candid photo, framed from the waist up, taken by a friend on a phone. An original fictional person who does not resemble any real model, actress, singer or public figure: " + f +
     ". She is strikingly, memorably beautiful in a natural way, with harmonious symmetrical features and a slim, fit, feminine figure, a mature, elegant, confident woman clearly around thirty years old, not a teenager or a girl in her early twenties, with a calm self-assured presence. Relaxed natural pose, a soft confident smile, looking into the lens. "
     "Minimal natural makeup. Real skin with visible fine texture and pores, tiny natural imperfections, no heavy retouching, no beauty filter, no plastic doll look, no exaggerated features. "
     "Location: a sunny European city street in soft late-afternoon light, cafe terraces softly out of focus behind, natural colors. "
     "Normal lens, no wide-angle distortion. No text, no readable signs, no logo, no watermark, no other people in focus.")
def gen(k):
    dest = D / f'{k}.jpg'
    if dest.exists(): print('exists', k); return
    r = c.monid_run(f'westf30-{k}-seedream-5.0-pro', 'bytedance', '/v1/image/seedream-5.0-pro',
        {"prompt": prompt(P[k]), "size": "1600x2848", "output_format": "jpeg", "watermark": False}, wait=120)
    u = r['output']['data'][0]['url']; c.download(u, dest)
    (D / f'{k}.json').write_text(json.dumps({"runId": r['runId'], "original_url": u, "expires": c.url_expiry(u)}, indent=1), encoding='utf-8')
with ThreadPoolExecutor(4) as ex: list(ex.map(gen, P))
