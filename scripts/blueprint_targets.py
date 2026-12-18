"""Extract the four blueprint silhouette targets (front, side, top, main 3/4) from the original image.

Run: uv run --python 3.12 --with opencv-python-headless --with numpy python scripts/blueprint_targets.py
Writes docs/blueprint_targets/{front,side,top,main}.png (binary silhouette masks).
"""
import cv2, numpy as np, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'references', 'classified', '05_blueprint', 'planetary_engine_blueprint.png')
OUT = os.path.join(ROOT, 'docs', 'blueprint_targets'); os.makedirs(OUT, exist_ok=True)
im = cv2.imread(SRC); gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); H, W = gray.shape
ink = (gray < 220).astype(np.uint8)
md = cv2.dilate(ink, np.ones((3, 3), np.uint8), iterations=1)
num, lab, stats, cents = cv2.connectedComponentsWithStats(md, 8)


def comp_by_bbox(pred):
    for i in range(1, num):
        x, y, ww, hh, area = stats[i]
        if pred(int(x), int(y), int(ww), int(hh)): return (lab == i).astype(np.uint8) * 255
    raise KeyError('component not found')


def fill_and_clean(comp, open_ks=(5, 5)):
    cnts, _ = cv2.findContours(comp, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    mask = np.zeros((H, W), np.uint8); cv2.drawContours(mask, [max(cnts, key=cv2.contourArea)], -1, 255, -1)
    if open_ks:
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, open_ks))
        _, lab2, st2, _ = cv2.connectedComponentsWithStats((mask > 0).astype(np.uint8), 8)
        mask = (lab2 == 1 + int(np.argmax(st2[1:, 4]))).astype(np.uint8) * 255
        cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        mask[:] = 0; cv2.drawContours(mask, [max(cnts, key=cv2.contourArea)], -1, 255, -1)
    return mask

front = fill_and_clean(comp_by_bbox(lambda x, y, w, h: x == 42 and y == 544))
side = fill_and_clean(comp_by_bbox(lambda x, y, w, h: x == 658 and y == 555))
top = fill_and_clean(comp_by_bbox(lambda x, y, w, h: x == 1252 and y == 29), open_ks=(7, 7))
main = comp_by_bbox(lambda x, y, w, h: x == 49 and y == 17)
# title/info block sits outside main silhouette fill; ensure that region is blank
main[:185, :340] = 0
cnts, _ = cv2.findContours(main, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
mainf = np.zeros((H, W), np.uint8); cv2.drawContours(mainf, [max(cnts, key=cv2.contourArea)], -1, 255, -1)
for name, m in [('front', front), ('side', side), ('top', top), ('main', mainf)]:
    ys, xs = np.where(m > 127)
    tight = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    cv2.imwrite(os.path.join(OUT, name + '.png'), tight)
    print('BP_TARGET', name, 'bbox', xs.min(), ys.min(), xs.max(), ys.max(), 'W,H', tight.shape[1], tight.shape[0], 'H/W', round(tight.shape[0] / tight.shape[1], 4))
