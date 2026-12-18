"""Compare v3 blueprint-engine orthographic silhouettes against blueprint line-art masks.

Metrics per view:
  - tight-bbox shape IoU / Dice: both silhouettes cropped to their own bounding boxes and
    the model mask is resampled to the reference bbox (isolates silhouette shape; the
    blueprint's hand-drawn panels have inconsistent aspect ratios: front H/W=.233,
    side H/W=.274, top H/W=.965 while the written spec is H/D=.24).
  - aspect error: model oracle silhouette H/W vs blueprint drawing H/W.
  - raw spec IoU: model rescaled isotropically to blueprint drawing width, bottom-centre
    aligned (no vertical stretch) — reported for transparency.
Writes docs/blueprint_silhouette_metrics.json and side-by-side overlays under
docs/blueprint_silhouettes/.
"""
import cv2, numpy as np, os, json, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BP = '/tmp/wee_blueprint'
TARGETS = os.path.join(ROOT, 'docs', 'blueprint_targets')
OUT = os.path.join(ROOT, 'docs', 'blueprint_silhouettes')
os.makedirs(OUT, exist_ok=True)


def tight(mask, th=127):
    ys, xs = np.where(mask > th)
    return mask[ys.min():ys.max()+1, xs.min():xs.max()+1]


def metrics(target, model):
    t = target > 127; m = model > 127
    inter = np.logical_and(t, m).sum(); union = np.logical_or(t, m).sum()
    iou = inter / union if union else 0.0
    dice = 2 * inter / (t.sum() + m.sum()) if (t.sum() + m.sum()) else 0.0
    return float(iou), float(dice), float(inter / t.sum()), float(inter / m.sum())


def run(views=('front', 'side', 'top', 'main'), save=True):
    out = {}
    for name in views:
        ref = cv2.imread(os.path.join(TARGETS, f'{name}.png'), 0)
        if ref is None:
            print('missing ref', name); continue
        ref = tight(ref)
        Ht, Wt = ref.shape
        im = cv2.imread(os.path.join(BP, f'render_{name}.png'), cv2.IMREAD_UNCHANGED)
        if im is None:
            print('missing render', name); continue
        alpha = im[:, :, 3] if im.ndim == 3 and im.shape[2] == 4 else cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        mod = tight(alpha)
        Hm, Wm = mod.shape
        # shape-normalised (bbox) comparison
        mod_n = cv2.resize(mod, (Wt, Ht), interpolation=cv2.INTER_AREA)
        iou, dice, prec, rec = metrics(ref, mod_n)
        # raw / aspect-preserving comparison: scale model uniformly to reference width
        sc = Wt / Wm
        nn_w = Wt; nn_h = int(round(Hm * sc))
        mod_raw = cv2.resize(mod, (nn_w, nn_h), interpolation=cv2.INTER_AREA)
        # canvas bottom-centre align, width same as ref
        canvas = np.zeros_like(ref)
        y0 = Ht - nn_h
        if y0 >= 0:
            canvas[y0:, :] = mod_raw
        else:
            canvas[:] = mod_raw[-y0:, :]
        iou_raw, dice_raw, _, _ = metrics(ref, canvas)
        if save:
            cv2.imwrite(os.path.join(OUT, f'model_{name}.png'), mod)
        out[name] = {'iou': round(iou, 4), 'dice': round(dice, 4), 'precision': round(prec, 4), 'recall': round(rec, 4),
                     'raw_uniform_iou': round(iou_raw, 4), 'raw_uniform_dice': round(dice_raw, 4),
                     'ref_bbox': [int(Wt), int(Ht)], 'ref_H_over_W': round(Ht / Wt, 4),
                     'model_bbox': [int(Wm), int(Hm)], 'model_H_over_W': round(Hm / Wm, 4),
                     'aspect_ratio_error_pct': round((Hm / Wm) / (Ht / Wt) * 100 - 100, 2)}
        if save:
            # overlay at reference bbox resolution, enlarged 2x for review
            vis = np.zeros((Ht, Wt, 3), np.uint8)
            vis[:] = (40, 40, 40)
            t = ref > 127; m = mod_n > 127
            vis[t & ~m] = (60, 60, 240)      # reference only = red (BGR)
            vis[m & ~t] = (240, 220, 30)     # model only = cyan-blue
            vis[t & m] = (235, 235, 235)     # overlap = white
            vis = cv2.resize(vis, (Wt * 2, Ht * 2), interpolation=cv2.INTER_NEAREST)
            cv2.putText(vis, f'{name}: IoU={iou:.3f} Dice={dice:.3f} (shape-normalised); raw uniform IoU={iou_raw:.3f}', (8, 18),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.48, (0, 255, 255), 1, cv2.LINE_AA)
            cv2.imwrite(os.path.join(OUT, f'overlay_{name}.png'), vis)
        print(name, out[name])
    if save:
        prev_path = os.path.join(ROOT, 'docs', 'blueprint_silhouette_metrics.json')
        prev = {}
        if os.path.exists(prev_path):
            try: prev = json.load(open(prev_path))
            except Exception: prev = {}
        prev.update(out)
        json.dump(prev, open(prev_path, 'w'), indent=2, ensure_ascii=False)
    return out


if __name__ == '__main__':
    run()
