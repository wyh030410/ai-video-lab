import sys, json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 'F:/trans/digital-human/scripts')
import dh_common as c
D = Path(__file__).resolve().parent
c.OUT, c.RUNS, c.BILL = D, D / 'runs', D / 'bill.md'
P = {
 'f1': "a 22-year-old Korean woman with a small oval face, soft straight brows, large gentle double-lidded eyes, long straight black hair with wispy see-through bangs, light dewy Korean makeup with gradient coral lips; wearing a cropped cream knit cardigan over a white top and small silver hoop earrings",
 'f2': "a 23-year-old Korean woman with a heart-shaped face, sharp elegant cat-like eyes, a high nose bridge, shoulder-length ash-brown layered hair with curtain bangs, clean glowing makeup with soft rose lips; wearing an oversized black leather jacket over a white cropped tee and a thin silver necklace",
 'm1': "a 23-year-old Korean man with a slim V-shaped face, clear fair skin, soft monolid eyes, straight brows, black comma-style hair with a side part falling over the forehead, very light natural grooming; wearing an oversized light-grey hoodie under a black bomber jacket and one small silver earring",
 'm2': "a 24-year-old Korean man with a defined jawline, double-lidded bright eyes, a straight nose, ash-brown two-block hair with a soft middle part, clean natural skin; wearing a loose white shirt over a white tee with a thin silver chain",
}
def prompt(f):
    return ("Vertical 9:16 candid photo, framed from the waist up, taken by a friend on a phone. An original fictional person who does not resemble any real idol, singer, actor or public figure: " + f +
     ". K-pop idol off-duty look: slim, stylish and polished but believable as a real person, relaxed natural pose, a small calm smile, looking into the lens. "
     "Real skin with fine texture and pores, no heavy retouching, no plastic doll look, no exaggerated features. Location: a quiet Seoul side street in soft overcast daylight, cafes softly out of focus behind, neutral natural colors. "
     "Normal lens, no wide-angle distortion. No text, no readable signs, no logo, no watermark, no other people in focus.")
def gen(k):
    dest = D / f'{k}.jpg'
    if dest.exists(): print('exists', k); return
    r = c.monid_run(f'kpop-{k}-seedream-5.0-pro', 'bytedance', '/v1/image/seedream-5.0-pro',
        {"prompt": prompt(P[k]), "size": "1600x2848", "output_format": "jpeg", "watermark": False}, wait=120)
    u = r['output']['data'][0]['url']; c.download(u, dest)
    (D / f'{k}.json').write_text(json.dumps({"runId": r['runId'], "original_url": u, "expires": c.url_expiry(u)}, indent=1), encoding='utf-8')
with ThreadPoolExecutor(4) as ex: list(ex.map(gen, P))
