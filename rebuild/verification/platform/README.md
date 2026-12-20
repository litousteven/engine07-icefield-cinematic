# M10 platform gate · M10.0 first recorded baseline

Date: 2026-12-19. **Status: optical gate is operational and rejects the frozen M09 intermediate draft. Platform geometry has NOT yet been changed; the goal remains active.**

> **v2 visibility correction (2026-12-19).** The v1 ROIs were isolated-object projections: they included pixels hidden in the actual M09 render by arms/M06/etc. A full-scene emission ID pass with all occluders retained now defines first-hit visible masks in `roi/` and `visibility/`. PLAT-D has only 3,784 visible sliver pixels in this single front view and its baseline energy ratio is >1, so **PLAT-D is GEOMETRY_ONLY** (real underside judged by geometry audit/ID evidence), not pretence optical failure. Thresholds unchanged. v2 M09 baseline: A σ1 .503/σ2 .596/coverage 25.6%; B .729/.776/47.8%; C .336/.386/20.0%; D geometry-only. A/B/C still FAIL coverage/ratio; whole gate FAIL. v1 tables below and its controls report are kept only as archived history; `platform-results.json`/`controls-results.json` now hold v2. Under v2, NC-02 flat decals no longer even pass optics, NC-03 remains rejected, oracle remains only optical ceiling. Trial05 under v2 remains rejected: A .774/.881/51.2% with flood .355; B 1.033/1.202/65.2% but flood .75; C .437/.502/32.0% with flood .50; D geometry-only.

## What is frozen

- `platform-gates.json` (one directory up): v1 optical thresholds plus mandatory grey-input guard and independent evidence requirements.
- `roi.json` and `roi/*-mask.png`: mutually exclusive responsibility masks in native 1833×1146 low-camera pixels.
- `baseline-front-grey.png`: frozen copy of the M09 `--grey` front preview, sha256 `38fd4023…ef217b`. Future candidate renders cannot overwrite this baseline.
- `front_mask.png` reference silhouette and local same-source grey reference JPEG are read-only.

PLAT-A/B/C/D cover the lower tiered drum collar, middle annular deck, inter-arm root platforms and near-tower front lip/underside. A/B are the `Stepped nozzle and drum` footprint (rows ≥250); C/D are the `inner horseshoe` footprint outside the drum and within a 160 px screen neighbourhood of it, restricted to rows above/below 600. Existing 21 small cooling grilles remain inside B, are visible in the baseline, and do not stand in for the rest of the deck. `roi-overlay.png` shows the annotation on the reference; the same masks tinted onto the M09 grey render expose the smooth thin surfaces.

## M09 baseline result: FAIL

Run: `python rebuild/platform_metrics.py --label M10.0-baseline-M09-grey --expect FAIL`

Gate requires grey luminance only: aggregate σ=1 gradient-energy ratio ≥ **0.60**, σ=2 ratio ≥ **0.60**, high-structure tile coverage ≥ **55%**. A tile is 32 px, has ≥45% ROI visible pixels, and counts as reference high-structure when reference σ=1 gradient mean ≥8. A high tile is covered when model/reference energy ≥0.50. An incremental flood guard rejects new high gradients on reference-quiet tiles where the baseline was also quiet.

| ROI | visible px | high-ref tiles | covered | coverage | σ1 model/ref | σ2 model/ref | σ4 model/ref | flood | optical |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| PLAT-A crown-seat tiers | 91228 | 60 | 18 | 30.0% | .465 | .567 | .685 | 0% | **FAIL** |
| PLAT-B middle annular deck | 191516 | 155 | 42 | 27.1% | .381 | .430 | .495 | 0% | **FAIL** |
| PLAT-C inter-arm root shoulders | 31598 | 26 | 6 | 23.1% | .365 | .441 | .599 | 0% | **FAIL** |
| PLAT-D front lip / underside | 63550 | 58 | 12 | 20.7% | .348 | .404 | .456 | 0% | **FAIL** |

`platform-heatmap.png` overlays the 32 px audit grid on the actual grey reference: green = covered high-structure tile, orange/yellow = weak, red = missing structure. Most of B and D is red; C is almost all red/orange; A has patchy coverage concentrated around already modelled zones. The baseline grey input passes the neutral-palette guard (mean pixel chroma 4.448 < 5.5). Whole gate is **FAIL** for all four regions plus missing G1/G4/G5/G6 candidate evidence. Geometry audit, object-ID visibility, physical positive control and human sign-off are still to be added before M10.0 is complete.

## Controls already run

Run: `python rebuild/platform_controls.py` → `controls-results.json` (synthetic control PNGs are regenerated, not committed).

| Control | Kind | Optical | Whole gate | Meaning |
|---|---|---|---|---|
| NC-01 baseline | frozen M09 grey | FAIL | FAIL | mandatory initial failure confirmed |
| NC-02 planar decals | synthetic flat gray pixels: bright rim/dark bed/slat lines | **PASS** (ratios 1.23–1.50) | **FAIL** | gradient metric alone can be gamed; geometry/ID/human evidence guard rejects it |
| NC-03 colour/noise only | M09 coloured PBR preview through grey gate | FAIL | FAIL | chroma guard rejects (mean chroma 7.2 >5.5); appearance not accepted as grey structure |
| NC-04 single-ROI trick | flat decals only on PLAT-B | FAIL | FAIL | other required regions expose partial cosmetic cheating |
| POS oracle luminance | reference grayscale itself | PASS (~1.0) | FAIL as candidate | shows optical ceiling attainable, but oracle is not authored geometry and has no evidence package |

Controls valid = **true**. NC-02 is a synthetic raster proof of the optical limitation, not a proposed fix. The physically authored positive control and single-view 3D cheat check remain for the M10.1 one-sector pilot.

## Reproduce / next gate use

```powershell
$env:PYTHONPATH = 'D:\litou\project\blender\engine\analysis\engine07-review\py_deps;D:\litou\project\blender\engine\analysis\engine07-review\full\rebuild'
python rebuild/platform_metrics.py --label M10.0-baseline-M09-grey --expect FAIL
python rebuild/platform_controls.py
# after rendering a candidate with blender_export.py --grey:
python rebuild/platform_metrics.py --label M10.1-sector-draft
```

M10.1 must replace the smooth responsibility surfaces with real thickness, ribs, cavities and mechanical assemblies, then supply independent geometry/ID/silhouette/human evidence. Optical improvement alone does not open the gate.

## M10.1 rejected grey trials (work in progress)

`rebuild/platform_detail.py` is the first authored platform candidate. It adds graded cast shoes on two carrier rings, seven bay-roof kits (trunnion housings, dark exchanger beds with alloy fins, service piston saddles/glands, copper bypass lines), and underside keel/tie rods/coffers/hangers. It is wired into `detail_geometry.add_details` for experiment only; the formal Blend and frozen `renders-grey` remain M09 and the candidate has not passed any final gate.

Trial history `iterations/M10.1-trial-grey-01..05.json` records successive material/geometry tuning; trials 01–04 are rejected. Trial 05 is the latest rejected candidate (24-sample grey), with previous rejected darkness/placement versions retained. Selected previews and heatmap: `trials/M10.1-trial-grey-05/`.

| trial05 ROI | σ1 ratio | σ2 ratio | high-tile coverage | incremental flood | optical |
|---|---:|---:|---:|---:|---|
| PLAT-A | .677 | .798 | 53.3% | .34 | FAIL |
| PLAT-B | .529 | .623 | 36.8% | .57 | FAIL |
| PLAT-C | .405 | .485 | 34.6% | .33 | FAIL |
| PLAT-D | .371 | .432 | 25.9% | 0% | FAIL |

Upper drive ring raises PLAT-A almost to coverage target; PLAT-B improves but floods quiet reference tiles; C and D remain structurally under-covered (D geometry mostly not visible in its frozen blue ROI). Fast raster check (not native IoU acceptance): top .921936 (up from .920315), front .957125 (up from .951735), oblique .903603 (down .000089 vs .903692, outside the ±.00005 tolerance) — oblique must be corrected. No M10.1 acceptance is claimed; `platform-results.json` and `renders-grey` are restored to frozen M09 FAIL baseline.

**Trial06 rejected (material-only experiment):** lightening upper carrier/roof mains to graphite reduces contrast but costs A coverage 51.2->44.2% and C sigma1 .437->.383 (coverage32->20%); B flood remains .75. Code restored to trial05 WIP. Trial06 JSON/previews archived. Next changes must be spatially selective using visible object IDs, not another global brightness sweep.

## Trial05 v2 object-ID attribution (round 5)
Added `trials/M10.1-trial-grey-05/id-attribution/` with first-hit emission masks for upper_ring / lower_ring / roof / underside and attribution.json. A: all 11 flood tiles overlap only upper_ring (6344 px); 21 weak high-ref tiles also on upper_ring. B: flood overlaps lower_ring3431 + roof1194 + upper267; all weak high-ref tiles are lower_ring7030 (roof86): same ring causes both, so changes must be angularly selective. C: two flood tiles at far right are roof only2048px; roof also covers most weak high-ref area. No candidate changed or accepted this round; no numerical threshold changed.

**Trial07 selective experiment:** Omitting add-ons on upper-ring blocks k={0,1,2,4,5} lowered PLAT-A flood .355->.16 (now under .20) while sigma1 .670/sigma2 .760 still pass; but coverage fell 51.2->41.9% (18/43). B/C unchanged (.75/.50 flood). Rejected; code restored to trial05. This proves selective attribution can fix flood but coverage must be recovered by adding on other weak tiles. Trial07 previews/JSON archived.

**Trial08 new best WIP (still rejected).** Simplify only upper-ring k=5 add-ons, keep remaining angles. v2: A sigma1 .753 sigma2 .856 coverage51.2% flood.23 (still slightly over .20); B unchanged flood.75 coverage65.2%; C unchanged .437/.502/.50; D geometry-only. Compared trial05 same A coverage with lower flood (.355->.23), ratios still comfortably pass; compared trial07 coverage recovered41.9->51.2% but flood slightly higher. Source kept at trial08 WIP. Still rejected, not promoted to formal blend or baseline. Next: remove one more quiet-tile contributor without sacrificing covered high tiles, and add structural relief on weak high-ref tiles.

**Trial09 rejected (no effect):** omitting top caps/louvres on lower-ring k=12 did not change A/B/C metrics at all (B flood .75 unchanged), meaning the flagged B quiet tiles are dominated by other lower-ring masses or roof/upper contributors rather than k12 decorations. Source restored to trial08; JSON/front preview archived. Need per-k first-hit decomposition of lower ring before another edit.

**Trial10 new best WIP (still rejected).** Lower-ring dark heavy shoes k=0 and k=12 changed recess->graphite only. v2 B flood .75->.62, sigma1 1.033->1.019, sigma2 1.202->1.186, coverage65.2 unchanged (ratios still pass); A/C metrics unchanged from trial08. Still rejected: B five flood tiles remain at x1024/1408 y384,1024/1120/1696 y416 with model energies11.8-18.1; not all edges were from those two dark masses. Next: isolate roof and upper-ring overlap pixels per remaining tile (flood attribution showed roof1194px and upper267px), and lighten/withdraw only those; recover A/C coverage separately. Trial10 kept as best WIP; formal model and baseline unchanged.

**Trial11 rejected (all lower-ring bodies graphite):** B flood stays .62 (remaining five tiles unchanged), sigma1 .990 sigma2 1.147 coverage65.2 still pass but no gain; confirms remaining flood edges are not the lower-ring material alternation. Code restored to trial10. Next target roof/upper-ring overlap on flood tiles by visible ID, not lower ring.

**Trial12 new best WIP (still rejected).** Omit entire front-centre bay0 roof kit as a diagnostic. v2: B flood .62->.38 (still above.20) while sigma1 1.025 sigma2 1.198 pass and coverage65.2 unchanged; C sigma1 .437->.456 sigma2 .502->.528 coverage32->36% (better, flood unchanged.50); A unchanged. Shows bay0 roof add-ons were mostly harmful on quiet B tiles and obscured better structure on C; still A/B/C FAIL. Next: keep bay0 omitted/redesign its structure lower contrast on quiet areas, address remaining B flood and C weak coverage. Formal baseline and blend untouched.

**Trial13 rejected (no effect):** also omitting bay3 roof kit leaves every A/B/C metric identical to trial12; bay3 is not a visible flood/coverage contributor in the front gate. Restored trial12. Remaining B flood stays .38 at x1024/1408 y384 and1696 y416; bay4/5/6 or upper/lower parts need separate ID attribution before next cut.

**Trial14 rejected (no effect):** also omitting bay4 roof kit leaves every trial12 metric identical; like bay3 it is not a visible front-gate contributor. Restored trial12. Remaining B flood .38 at three tiles is therefore attributable to upper/lower ring masses or visible roof overflow from a bay not yet identified; material-only lower-ring trials10/11 did not remove it. Next diagnostic should render per-bay roof IDs for bays1,2,5,6 and per-k lower ring IDs rather than omit further bays blindly.

**Trial16 (video-inspired crown gothic A-frames), new best WIP but still rejected.** Added 14 real leaning steel braces from upper flange ring into crown skirt, each twin struts + graphite foot shoes + tie + alloy apex cap (video P1 HD 28-35s reference). Diagnostic also omits all roof kits (T15 base). v2: A sigma1 .965 sigma2 1.052 coverage24/43=55.8% PASSES coverage and ratios; only quiet-tile flood .55 remains FAIL. B sigma1 .990 sigma2 1.162 coverage60.9% PASSES; only flood .25 (2 tiles, slightly over.20). C sigma1 .457 sigma2 .524 coverage34% flood0; ratios and coverage still FAIL. D geometry-only. So gothic braces recover A coverage above threshold but flood strong edges; must make them selective/less contrast on quiet tiles. T15 had A .754/.857/51.2/.23; T16 shows braces are effective structural density, not just material. Archive JSON/previews; formal baseline/blend unchanged; no acceptance claim.

**Trial17 new best WIP (still rejected):** keep only gothic crown braces k={0,3,4} that cover the two newly recovered high-reference A tiles; omit other 11 brace sets. A flood .55->.42, sigma1 .965->.862 sigma2 1.052->.956 still pass, coverage remains24/43=55.8% pass. B unchanged .990/1.162/60.9%/flood.25. C unchanged .457/.524/34%/flood0. Only remaining A fail flood.42; B fail flood.25; C ratios/coverage. D geometry-only. Strong evidence selective video-inspired braces help; still need reduce quiet-tile edges and build C structure. Archive JSON/previews, formal assets untouched.

**Trial18 rejected:** remove gothic brace k3 only (keep0,4): A flood .42->.26 improves but coverage55.8->53.5% (23/43) drops below55 and sigma1.799 sigma2.899 still pass. B/C unchanged, still FAIL. **Trial19 rejected:** keep k3 but alloy lighter struts and omit graphite foot/alloy cap: metrics equal trial17 (A .864/.960/55.8%/flood.42) no flood improvement. Source restored trial17 (best WIP). Next needs geometry placement at high-ref tiles rather than brace material change.

**User review of trial17: rejected as visually far too sparse vs reference. Response trial20–22 (visual-first WIP):** restored all seven roof kits (trial21), then added 5 pairs of terraced flank blocks per bay following fitted roof boundary toward both arm roots, with arrestor covers and recessed slots (trial22). trial22 grey v2: A .862/.955/coverage55.8%/flood.42; B1.018/1.186/65.2%/flood.62; C.439/.503/32%/flood.50; D geometry-only. Still FAIL numerically, but much more visible platform detail than trial17; color24 preview archived under trials/M10.1-trial22-color-preview. No acceptance claim/formal blend update. Next per user direction: prioritize visible reference fidelity and density beyond metric micro-fitting.

**Trial23 visual-first WIP (not accepted):** based on 720p white model's dense tooth band around wide crown ring, add 56 real vertical cooling fins around upper carrier, plus trial22 full roofs/outer wing terraces. Grey24 v2: A .957/1.052 coverage26/43=60.5% (highest yet) flood.58; B1.075/1.238 coverage65.2% flood.62; C.439/.503/32%/.50; D geometry-only. Fin band clearly visible as rhythmic collar; still far from reference density and fails gates. Color24 preview archived. User said visual fidelity over metrics; keep richer trial23 as review WIP, not formal blend. Next: larger layered petal armor/flange rings and terrace decking on visible shoulders.

**Trial24 rejected (no measurable/visual gain):** adding up to five radial rows of inner flank terraces under outer wing: all A/B/C/D metrics identical to trial23; top preview shows blocks effectively hidden beneath arm decks/roof silhouette. Restored trial23. Avoid adding hidden geometry for counts; visible front/foliage surfaces must be identified from render IDs.

**Trial25 visual-first WIP (not accepted):** restore complete14 gothic buttress frames around crown collar instead of metric-pruned only3, alongside trial23 dense radiator fins/full roofs. Grey24 v2: A1.059/1.148 coverage60.5% flood.71; B1.075/1.238 coverage65.2% flood.62; C.439/.503/32%/.50; D geometry-only. More visible reference-like open triangular work above the fin belt; still visually distant from reference dense turret and FAILs gate. Kept as richest visual WIP pending more structural expansion; formal blend/baseline untouched.

**Trial26 new visual-first WIP (not accepted):** 720p white-clay reference shows broad overlapping armor petals on its wide turret. Add 28 thick sloped plate petals below the fin band, spanning r13.57..14.88 from z13.135 down to12.555 with individual raised alloy center ribs and two graphite clamp studs each; full14 gothic braces/fins/roofs remain. Grey24 v2: A1.137/1.228 coverage30/43=69.8% flood.74; B1.229/1.411 coverage65.2% flood.75; C.439/.503/32%/.50; D geometry-only. Structurally more massive layered shoulder like video; still far from overall target density and fails quiet-tile/flood and C. Formal assets untouched.

**Trial27 new visual-first WIP (not accepted):** add 56 deep radial lower-turret cooling buttress fins around r15.35 bridging staggered lower-ring shoes and crown petals, with taller every fourth; keep all14 gothic braces,56 upper fins,28 petals/full roofs. Grey24 v2 A1.137/1.228 coverage69.8% flood.74; B1.312/1.500 coverage19/23=82.6% flood.75; C.439/.503/32%/.50; D geometry-only. Front now shows two stacked fluted rings below crown and a massive stepped turret apron closer to720p white model silhouette; still gray material far below reference mechanical density across shoulders and fails gate flood/C/D. Formal assets untouched.

**Trial28 new visual-first WIP (not accepted):** add 28 staggered lower steel petals beneath the original28 alloy/steel petals, offset half pitch, extending r13.69..15.08 z12.99..12.195, each with alloy center rib and 2 graphite clamps. Together with lower56 fins/upper56 fins/14 gothic braces/full roofs ring now reads as thick two-tier fish-scale armored drum. Grey24 v2 A1.147/1.240/69.8%/.74; B1.324/1.533/82.6%/.88; C.439/.503/32%/.50; D geometry-only. More reference-like wide turret, still far from crowded frames and fails flood/C/D; formal assets untouched.

**Trial29 rejected diagnostic:** first camera-ray script wrongly scaled view_frame by focal length, so supposed PLAT-C overlays landed on a right-side arm shoulder at pixels~1280,820; C unchanged. Reverted; corrected using view_frame z directly and verified each hit reprojects to same pixel.

**Trial30 (ray-guided main exchanger face):** corrected hits show C wedge is bay roofs. Added to all7 main exchanger outer radial faces: graphite vent cassette backing,13 raised alloy/steel vertical heat-sink fins with alternating heights/dark gaps, three horizontal ties, two gothic A-brace beams with alloy apex pin, six cassette clamp nuts, twin copper downcomers with unions. C sigma1 .439->.506, sigma2 .503->.562, coverage16->21/50=42%, flood.50; A/B unchanged. Real visible central platform front at image centre now has rich radiator cassette instead of smooth wall. Still C below absolute thresholds at this trial.

**Trial31 (ray-guided rim compressor face):** remaining lower C hits land on outer radial face of rim compressor at r~21.8. Added second graphite intake bed across face,17 vertical raised alloy/steel heat-sink fins (alternating two short), two cross bars, four radial clamp nuts and copper feed hose with union. C sigma1 .652 (passes.60), sigma2 .673(passes), coverage29/50=58%(passes55), flood.50. A1.147/1.240/69.8%/.74; B1.324/1.533/82.6%/.88; D geometry-only. FIRST time all A/B/C absolute energy ratios and high-reference coverage pass; all still fail incremental quiet-tile flood (.74/.88/.50 vs max.20). D still missing. Visual front center now has two stacked dense grilles, ribs, copper tubes and gothic brace. Archive trial30/31 previews/reports. Formal assets untouched; not accepted.

**Trial32 macro-pivot WIP after user resumed M10 (not accepted):** original side-by-side showed our drum too circular/uniform; add7 non-uniform heavy tapered trapezoid cooling cowls around each bay main exchanger. Cowl heights varied (1.08,.78,.96,.68,.93,.73,.89 m scaled): thick raked front/back lips+side cheeks real chamfered steel prisms with alloy crown trims; deep graphite vent pockets on cheeks; front lip has recessed deep intake slot with11 raised alloy/steel bars; bolted clamp cheeks/stiffeners. Grey24 v2 A1.146/1.239/69.8%/.74; B1.265/1.428/coverage20/23=87%/.88; C.674/.701/58%/.50; D geometry-only. Front now reads taller boxy grille tower instead of only round gear; top shows7 varied cooling castles around crown. Still floods hugely and visual reference remains denser with more angular shoulder mass/braces; no formal promotion. Archive grey/color previews+JSON.

**Trial33 new angular-structure WIP (not accepted):** each bay gets two thick steel flying-buttress struts from the high cooling-cowl crown yoke outward/down to fitted roof flanks at rel±7.35° r20.38, with graphite anchor soles+alloy saddles, radial alloy yoke pins, graphite gusset cheeks with twin alloy clamp studs. Real connecting structure follows actual roof; visually front cowl tower now braced diagonally into shoulders instead of isolated box. Grey24 v2 A1.145/1.239/69.8%/.74; B1.275/1.436/87.0%/.88; C.712/.748/coverage31/50=62%/.50; D geometry-only. Absolute A/B/C ratios+coverage still pass; flood all still FAIL and D/G1/human missing. Archive grey/color previews+JSON; formal assets untouched.

**Trial34 new visual WIP (not accepted):** each cowl flank gets3 parallel service pipes down the actual roof: two substantial steel/graphite pressure lines radius.105 and one warm copper return radius.055, routed from high cowl side through elbow to fitted roof points at r20.74/r21.36/r21.86, with alloy clamp collars at elbow/foot and copper bulkhead gland. Grey24 v2 A1.145/1.239/69.8%/.74; B1.291/1.446/coverage21/23=91.3%/.88; C.754/.768/coverage33/50=66%/.75; D geometry-only. Visible thick pipe bundles tied into roof raise C coverage62→66%, ratios grow; B coverage87→91.3%. All still FAIL flood (.74/.88/.75), D/G1/physical positive/human missing. Archive grey/color previews+JSON; formal assets untouched.

**Trial35 new visual WIP (not accepted):** corrected first-hit rays of remaining C red tiles show outer radial faces of flanking steel shoulder blocks. Add to both flank blocks per bay: graphite cooling cavity backing,10 raised alloy/steel vertical heat-exchange fins with varied heights, two horizontal tie frames, four radial clamps and copper jumper with union. All fused to existing block outer face r~21.65..21.89. Grey24 v2 A1.145/1.238/69.8%/.74; B1.290/1.445/91.3%/.88; C.903/.891/coverage42/50=84% (was66%)/flood1.00; D geometry-only. Massive C absolute coverage/energy gain and visible triple grille arrays flanking heavy central cowl, but flood now every baseline-quiet tile high and D/G1/human missing. All gates FAIL. Archive previews+JSON; formal assets untouched.

### G4 raw geometry audit diagnostic (started round45; NOT G4 PASS)

New [ebuild/platform_geometry_audit.py](../../../platform_geometry_audit.py) reopens a saved .blend and measures only authored Platform* mesh objects directly in world space (not optical proxy). Results under geometry-audit/trial35-raw.json and geometry-audit/m09-formal-zero-raw.json. Trial35 candidate:97 authored platform mesh datablocks (material/subsystem merged),53,464 vertices,34,590 polygons≈93,312 triangles, surface area7,408.46 world², normal-bin effective entropy60.23, orientation fractions: horizontal40.43%/vertical41.31%/sloped18.26%, 32 elevation slabs≥.5% area from z5.75..14.5, max single polygon8.95m². Underside-prefixed subgroup:14 mesh datablocks,6,608 verts,840.81m², z6.90..8.45. Formal M09 reopened same script:4,751 scene meshes but ZERO Platform-prefixed meshes/area → attributive negative baseline. claimed_gate_pass=false,status RAW_DIAGNOSTIC_ONLY_NOT_G4_SIGNOFF: no frozen absolute thresholds yet, local depth variance, minimum thickness, connected-solid separation, true open-slot ray tests, suspended-sheet ratio still missing. Raw measurements are not evidence of PASS. No platform_metrics --evidence PASS supplied.


### G5 diagnostic ID visibility masks for trial35 (round46; NOT G5/human PASS)

New ebuild/platform_id_visibility.py replaced each mesh with flat emission diagnostic IDs in a reopened saved candidate, assigning non-platform meshes black emission still occluding. Three existing native cameras rendered with transparent film/Standard view: low1833x1146, overhead1085x1080, threequarter720x416. Archive id-visibility-trial35/. Palette categories: crown armor petals pink; radiator bands cyan; gothic crown buttresses yellow; cooling cowls/flying buttresses green; roof exchanger outer-face grilles blue; rim compressor intake mint; outer shoulder face grilles orange; shoulder pipe bundles purple; other roof machinery white; crown-ring/turntable grey; underside brown. Pixel stats low:196040 total platform-visible pixels, non-platform occluders928533 opaque pixels. Low ROI attribution: PLAT-A has gothic buttresses6799px, crown petals3628, crown/turntable13611; PLAT-B crown petals9112, radiator3787, cowls/flyers6201, pipes789, roof machinery1422, underside2171, crown/turntable13427; PLAT-C roof exchanger grilles3538, rim intake5207, outer-shoulder grilles5606, pipes3773, roof machinery29992, cowls/flyers1657; PLAT-D only15 underside +8 other roof-labeled px (underside mostly occluded; GEOMETRY_ONLY remains). Overhead/threequarter stats included. Masks are DIAGNOSTIC ID VISIBILITY ONLY: no manual gap-patch clearance list/Human G6; not supplied as PASS evidence. No formal assets changed.

### D underside visual diagnostic round47 (NOT PASS)

Dedicated unsaved diagnostic camera below front (0,-21,1.2)→(0,0,7.15),30mm, colour32 at1600x900 rendered candidate trial35. underside-diagnostics/trial35-underside-diagnostic.png shows underside hardware at near-root arch corners (ribs/keels clusters) but the large central underside belly is still a broad smooth dark saucer; lighting is dim, and this is not a reference-camera calibrated image. Confirms D/G4 remains real gap: raw underside area840.81m2 exists but geometry centrality/thickness/open cavity audit and visual semantic coverage not complete. Not supplied as acceptance evidence.

