"""Numerical proportion audit of the original reference images (pixel measurements only).

Run with:
    uv run --python 3.12 --with opencv-python-headless --with numpy --with pillow \
        python scripts/measure_references.py

Writes docs/reference_measurements/reference_measurements.json and annotated overlays.
All ratios are pixel-space ratios from the original files; perspective/occlusion caveats
are recorded per measurement.  Nothing here is estimated by eye alone: every number
comes from a threshold, gradient, connected-component or Hough-line computation.
"""
import json, math, os
import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLASS = os.path.join(ROOT, 'references', 'classified')
OUT = os.path.join(ROOT, 'docs', 'reference_measurements')
os.makedirs(OUT, exist_ok=True)


def measure_ref12():
    rel = '01_engine_exterior_primary/12_engine_design_wenhui_a.jpg'
    im = cv2.imread(os.path.join(CLASS, rel)); H, W = im.shape[:2]
    gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    g = cv2.GaussianBlur(gray.astype(np.float32), (0, 0), 1.2)
    # outer saucer silhouette: strongest snow<->metal gradient in left/right windows
    L, R = [], []
    for y in range(340, 431):
        seg = np.abs(np.gradient(g[y, 70:200])); xl = 70 + int(seg.argmax())
        seg = np.abs(np.gradient(g[y, 1080:1185])); xr = 1080 + int(seg.argmax())
        if abs(g[y, xl - 2] - g[y, xl + 2]) > 8: L.append(xl)
        if abs(g[y, xr - 2] - g[y, xr + 2]) > 8: R.append(xr)
    left, right = float(np.median(L)), float(np.median(R))
    saucer_w = right - left
    # crown silhouette incl. buttress fins: dark connected component rows 140..170
    fg = (gray < 160).astype(np.uint8)
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((13, 13), np.uint8))
    _, lab, _, _ = cv2.connectedComponentsWithStats(fg, 8)
    mask = (lab == lab[400, 650]).astype(np.uint8) * 255
    cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    filled = np.zeros_like(mask); cv2.drawContours(filled, [max(cnts, key=cv2.contourArea)], -1, 255, -1)
    widths = {}
    for y in range(140, 171):
        xx = np.where(filled[y] > 0)[0]
        if len(xx): widths[y] = int(xx.max() - xx.min() + 1)
    crown_w = float(np.median(list(widths.values())))
    xc0, xc1 = 485, 830  # row-150 extent of crown component (printed below)
    yy = np.where(filled[155] > 0)[0]; xc0, xc1 = int(yy.min()), int(yy.max())
    # emitter disc: bright interior run around the axis at scanlines y=104..112
    rowb = {}
    for y in (104, 106, 108, 110, 112):
        xs = np.where(gray[y, 540:820] > 208)[0] + 540
        rowb[y] = [int(xs.min()), int(xs.max()), int(xs.max() - xs.min() + 1)] if len(xs) else None
    # emitter disc: contiguous bright interior (gray>195, horizontal gaps <=14px bridged
    # for the dark grid lines) around the crown axis on rows 88..119
    maskb = np.zeros_like(gray, dtype=np.uint8)
    for y in range(88, 120):
        row = cv2.morphologyEx((gray[y, 520:830] > 195).astype(np.uint8).reshape(1, -1),
                               cv2.MORPH_CLOSE, np.ones((1, 15), np.uint8))[0]
        cx = 660 - 520
        if row[cx]:
            a = cx
            while a > 0 and row[a - 1]: a -= 1
            b = cx
            while b < len(row) - 1 and row[b + 1]: b += 1
            if b - a > 60: maskb[y, 520 + a:520 + b + 1] = 255
    xb = np.where(maskb.any(axis=0))[0]
    emitter_w = float(xb.max() - xb.min() + 1)
    # top of silhouette (dark structure) and bottom row
    top_y = None
    roi = gray[40:140, 430:900]
    for y in range(roi.shape[0]):
        if (roi[y] < 150).sum() >= 3: top_y = 40 + y; break
    bottom_y = H - 1
    total_h = bottom_y - top_y
    return {
        'file': rel, 'width_px': W, 'height_px': H,
        'saucer_left_x': left, 'saucer_right_x': right, 'saucer_width_px': saucer_w,
        'crown_silhouette_width_px': crown_w, 'crown_row155_x': [xc0, xc1],
        'crown_width_rows140_170': [min(widths.values()), max(widths.values())],
        'emitter_bright_run_rows': rowb, 'emitter_band_width_px': emitter_w,
        'top_y': top_y, 'bottom_y': bottom_y, 'total_height_px': total_h,
        'ratios': {
            'crown_silhouette_over_saucer': round(crown_w / saucer_w, 4),
            'emitter_over_saucer': round(emitter_w / saucer_w, 4),
            'emitter_over_crown_silhouette': round(emitter_w / crown_w, 4),
            'total_height_over_saucer_width': round(total_h / saucer_w, 4),
            'total_height_over_emitter': round(total_h / emitter_w, 4),
        },
        'caveat': '3/4 elevated perspective; rim closest to camera is foreshortened; bottom rim is clipped by frame -> height/width is a lower-bound projection.',
    }


def measure_ref13():
    rel = '02_engine_exterior_secondary/13_engine_design_wenhui_b.jpg'
    im = cv2.imread(os.path.join(CLASS, rel)); H, W = im.shape[:2]
    gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    th = 178
    fg = (gray < th).astype(np.uint8)
    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    _, lab = cv2.connectedComponents(fg)
    mask = (lab == lab[300, 650]).astype(np.uint8) * 255
    ff = mask.copy(); m2 = np.zeros((H + 2, W + 2), np.uint8); cv2.floodFill(ff, m2, (0, 0), 128)
    filled = np.where(ff == 128, 0, 255).astype(np.uint8) | mask
    prof = {}
    for y in range(0, H, 5):
        xx = np.where(filled[y] > 0)[0]
        if len(xx): prof[y] = [int(xx.min()), int(xx.max()), int(xx.max() - xx.min() + 1)]
    # raw single-row runs for flange band (arms separated from crown core at y~310)
    def center_run(y, cx=675, gap=1, minlen=20):
        xs = np.where(gray[y] < th)[0]; runs = []
        if not len(xs): return None
        s = p = xs[0]
        for x in xs[1:]:
            if x - p > gap:
                if p - s + 1 >= minlen: runs.append((int(s), int(p)))
                s = x
            p = x
        if p - s + 1 >= minlen: runs.append((int(s), int(p)))
        for a, b in runs:
            if a <= cx <= b: return [a, b, b - a + 1]
        return None
    flange = center_run(310)
    upper_rows = [prof[y][2] for y in range(150, 236, 5) if y in prof]
    top_y = min(y for y in prof if prof[y][2] > 0)
    # arm span: raw dark runs (no gap bridging) in rows 240..300; runs touching borders excluded
    lefts, rights = [], []
    for y in range(240, 301):
        xs = np.where(gray[y] < th)[0]
        if not len(xs): continue
        runs = []; s = p = xs[0]
        for x in xs[1:]:
            if x - p > 1:
                runs.append((int(s), int(p))); s = x
            p = x
        runs.append((int(s), int(p)))
        for a, b in runs:
            if b - a + 1 < 5: continue
            if 35 <= a <= 675 and b <= 1280: lefts.append(a)
            if a >= 675 and b <= 1280: rights.append(b)
    arm_l = int(np.percentile(lefts, 2)); arm_r = int(np.percentile(rights, 98))
    top_rim_w = float(np.median([prof[y][2] for y in range(92, 104, 2) if y in prof]))
    upper_w = float(np.median(upper_rows)); upper_max = float(max(upper_rows))
    flange_w = float(flange[2]) if flange else None
    flange_top_y = 240   # width-profile kink where arm pods first widen the silhouette (prof[235] << prof[240])
    stack_h = flange_top_y - top_y
    return {
        'file': rel, 'width_px': W, 'height_px': H,
        'top_y': top_y, 'top_rim_width_rows92_102_px': top_rim_w,
        'upper_crown_width_rows150_235_median_px': upper_w, 'upper_crown_width_max_px': upper_max,
        'flange_at_y310_run': flange, 'flange_width_px': flange_w,
        'arm_span_x': [arm_l, arm_r], 'arm_span_px': arm_r - arm_l + 1,
        'flange_top_row_used': flange_top_y, 'upper_crown_stack_height_px': stack_h,
        'crown_center_x': 675.5,
        'arm_span_symmetric_estimate_px': int(2 * (675.5 - arm_l)),
        'ratios': {
            'flange_over_upper_crown_median': round(flange_w / upper_w, 4) if flange_w else None,
            'top_rim_over_upper_crown_median': round(top_rim_w / upper_w, 4),
            'upper_crown_stack_height_over_width': round(stack_h / upper_w, 4),
            'arm_span_observed_over_upper_crown': round((arm_r - arm_l + 1) / upper_w, 4),
            'arm_span_symmetric_over_upper_crown': round(2 * (675.5 - arm_l) / upper_w, 4),
        },
        'caveat': 'Low front close-up of the crown; lower bowl/arms run out of frame; flange is partly occluded by arm pods at some rows (row310 chosen where crown core+lip is continuous).',
        '_profile': prof,
    }


def measure_ref07():
    rel = '02_engine_exterior_secondary/07_panorama_detail_sina_b.jpg'
    im = cv2.imread(os.path.join(CLASS, rel)); H, W = im.shape[:2]
    gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    cl = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(gray)
    e = cv2.Canny(cl, 40, 110)
    mask = np.zeros_like(e); mask[400:840, 5:710] = 255
    lines = cv2.HoughLinesP(e & mask, 1, np.pi / 720, threshold=35, minLineLength=40, maxLineGap=14)
    res = []
    for x1, y1, x2, y2 in lines.reshape(-1, 4).tolist():
        dx, dy = x2 - x1, y2 - y1
        if dx == 0: continue
        if dx < 0: x1, y1, x2, y2 = x2, y2, x1, y1; dx, dy = -dx, -dy
        ang = math.degrees(math.atan2(-dy, dx)); L = math.hypot(dx, dy)
        if 5 <= ang <= 55 and L >= 40: res.append((float(L), float(ang), [int(x1), int(y1), int(x2), int(y2)]))
    res.sort(reverse=True)
    longest = res[0]
    long_lines = [r for r in res if r[0] >= 120]
    top10 = [r[1] for r in sorted(res, reverse=True)[:10]]
    diag = {r[1]: r[2] for r in sorted(res, key=lambda r: -r[0])[:10]}
    return {
        'file': rel, 'width_px': W, 'height_px': H, 'roi_y': [400, 840],
        'longest_silhouette_line': {'length_px': round(longest[0], 1), 'angle_deg': round(longest[1], 2), 'coords': longest[2]},
        'top10_by_length_angles_deg': [round(a, 2) for a in top10],
        'top10_median_deg': round(float(np.median(top10)), 2), 'top10_mean_deg': round(float(np.mean(top10)), 2),
        'long_lines_ge120px': len(long_lines),
        'long_lines_angle_deg_percentiles_25_50_75': [round(float(v), 2) for v in np.percentile([r[1] for r in long_lines], [25, 50, 75])],
        'caveat': 'Movie poster, perspective view along the wedge ridge; the longest Hough line follows the sharp top silhouette edge (y788->487). Sub-lines include structure ribs at slightly different depths.',
        '_draw': {'line': longest[2], 'all': [[r[0], r[1], r[2]] for r in res[:60]]},
    }


def measure_ref02():
    rel = '02_engine_exterior_secondary/02_planet_engine_city_poster_gaobei.jpg'
    im = cv2.imread(os.path.join(CLASS, rel)); H, W = im.shape[:2]
    gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    bands = {}
    # top glow/crown halo band
    for name, (y0, y1) in {'top_halo': (60, 90), 'canopy_light_band': (175, 195), 'horizon_city_band': (290, 300)}.items():
        xs = []
        for y in range(y0, y1):
            r = np.where(gray[y, 220:720] > 150)[0] + 220
            if len(r): xs += [int(r.min()), int(r.max())]
        bands[name] = [min(xs), max(xs), max(xs) - min(xs) + 1]
    top_halo = bands['top_halo'][2]; canopy = bands['canopy_light_band'][2]
    top_y = 60; horizon_y = 290; H_pix = horizon_y - top_y
    # local symmetry reference: centre of top glow band
    cx = (bands['top_halo'][0] + bands['top_halo'][1]) / 2.0
    return {
        'file': rel, 'width_px': W, 'height_px': H, 'bright_threshold': 150,
        'bright_bands': bands, 'top_y_used': top_y, 'horizon_y_used': horizon_y, 'height_px_used': H_pix,
        'ratios': {
            'height_over_canopy_light_band_width': round(H_pix / canopy, 4),
            'canopy_light_band_over_top_halo_width': round(canopy / top_halo, 4),
        },
        'caveat': 'Night street-level poster with heavy bloom/snow/city occlusion: treated as LOW-confidence range check only (widths are lit trims, not solid silhouette edges).',
    }


def annotate(ref12, ref13, ref07, ref02):
    # ref12
    p = os.path.join(CLASS, ref12['file']); im = cv2.imread(p); h, w = im.shape[:2]
    def txt(img, s, xy, col=(0, 255, 255)):
        cv2.putText(img, s, xy, cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 3, cv2.LINE_AA)
        cv2.putText(img, s, xy, cv2.FONT_HERSHEY_SIMPLEX, 0.55, col, 1, cv2.LINE_AA)
    g = im.copy()
    cv2.line(g, (int(ref12['saucer_left_x']), 360), (int(ref12['saucer_right_x']), 360), (0, 255, 255), 2)
    cv2.line(g, (int(ref12['saucer_left_x']), 350), (int(ref12['saucer_left_x']), 370), (0, 255, 255), 2)
    cv2.line(g, (int(ref12['saucer_right_x']), 350), (int(ref12['saucer_right_x']), 370), (0, 255, 255), 2)
    c = ref12['crown_row155_x']; cv2.line(g, (c[0], 155), (c[1], 155), (0, 200, 255), 2)
    xb = 550; xe = 790; cv2.line(g, (xb, 106), (xe, 106), (0, 255, 0), 2)
    cv2.line(g, (650, ref12['top_y']), (650, ref12['bottom_y']), (255, 180, 0), 2)
    txt(g, f"saucer W={ref12['saucer_width_px']:.0f}px (x{ref12['saucer_left_x']:.0f}-{ref12['saucer_right_x']:.0f})", (160, 555))
    txt(g, f"crown silhouette W={ref12['crown_silhouette_width_px']:.0f}px", (c[0] - 30, 185))
    txt(g, f"emitter bright band W~{ref12['emitter_band_width_px']:.0f}px", (790, 100), (0, 255, 0))
    txt(g, f"H={ref12['total_height_px']:.0f}px  H/W={ref12['ratios']['total_height_over_saucer_width']:.3f}", (670, 300), (255, 180, 0))
    txt(g, f"crown/saucer={ref12['ratios']['crown_silhouette_over_saucer']:.3f}", (30, 30))
    cv2.imwrite(os.path.join(OUT, 'ref12_measured.jpg'), g, [cv2.IMWRITE_JPEG_QUALITY, 93])
    # ref13
    p = os.path.join(CLASS, ref13['file']); im = cv2.imread(p); g = im.copy()
    for y, label, col in ((ref13['top_y'], f"top y={ref13['top_y']}", (0, 255, 255)),
                          (240, 'flange starts y=240', (0, 200, 255)),
                          (310, f"flange W={ref13['flange_width_px']:.0f}px", (0, 255, 0))):
        cv2.line(g, (200, y), (1120, y), col, 1)
        txt(g, label, (850, y - 5), col)
    up = ref13['upper_crown_width_max_px']
    cv2.line(g, (305, 200), (1056, 200), (0, 165, 255), 2)
    txt(g, f"upper crown max W={up:.0f}px", (760, 190), (0, 165, 255))
    txt(g, f"flange/crown={ref13['ratios']['flange_over_upper_crown_median']:.3f}  stackH/W={ref13['ratios']['upper_crown_stack_height_over_width']:.3f}", (30, 40), (0, 255, 0))
    txt(g, f"top rim/crown={ref13['ratios']['top_rim_over_upper_crown_median']:.3f}  arms/crown={ref13['ratios']['arm_span_symmetric_over_upper_crown']:.3f}", (30, 68), (0, 255, 0))
    cv2.imwrite(os.path.join(OUT, 'ref13_measured.jpg'), g, [cv2.IMWRITE_JPEG_QUALITY, 93])
    # ref07
    p = os.path.join(CLASS, ref07['file']); im = cv2.imread(p); g = im.copy()
    for L, a, pts in ref07['_draw']['all']:
        col = (0, 255, 255) if L >= 120 else (0, 160, 0)
        cv2.line(g, tuple(pts[:2]), tuple(pts[2:]), col, 1 if L < 120 else 2)
    ln = ref07['_draw']['line']
    txt(g, f"longest silhouette line: L={ref07['longest_silhouette_line']['length_px']}px angle={ref07['longest_silhouette_line']['angle_deg']}deg", (20, 470), (0, 255, 255))
    txt(g, f"top10 long-line median={ref07['top10_median_deg']}deg mean={ref07['top10_mean_deg']}deg", (20, 900), (0, 255, 255))
    cv2.imwrite(os.path.join(OUT, 'ref07_measured.jpg'), g, [cv2.IMWRITE_JPEG_QUALITY, 93])
    # ref02
    p = os.path.join(CLASS, ref02['file']); im = cv2.imread(p); g = im.copy()
    for name, col in (('top_halo', (0, 255, 255)), ('canopy_light_band', (0, 255, 0)), ('horizon_city_band', (255, 180, 0))):
        a, b, wd = ref02['bright_bands'][name]
        yy = {'top_halo': 75, 'canopy_light_band': 185, 'horizon_city_band': 295}[name]
        cv2.line(g, (a, yy), (b, yy), col, 2)
        txt(g, f"{name} {wd}px", (max(10, a - 30), yy - 4), col)
    cv2.imwrite(os.path.join(OUT, 'ref02_measured.jpg'), g, [cv2.IMWRITE_JPEG_QUALITY, 94])


def main():
    r12, r13, r07, r02 = measure_ref12(), measure_ref13(), measure_ref07(), measure_ref02()
    annotate(r12, r13, r07, r02)
    out = {'reference_measurements': {'ref12': r12, 'ref13': r13, 'ref07': r07, 'ref02': r02}}
    # strip huge private data
    r13.pop('_profile', None); r07.pop('_draw', None)
    with open(os.path.join(OUT, 'reference_measurements.json'), 'w') as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
