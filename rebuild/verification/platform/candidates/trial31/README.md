# M10 trial31 review candidate (WIP — NOT ACCEPTED)

Open `Engine07-M10-trial31-WIP.blend` in Blender 5.3.1. 4824 mesh objects in overhead/three-quarter scenes; independently reopened successfully with `verify_final.py`. This is a self-contained visual review WIP, NOT the formal rebuild and NOT a completion claim.

Colour40 native previews (1833x1146 front,1085x1080 top,720x416 oblique) show: thick two-tier overlapping crown armor petals,14 gothic buttress frames,56 upper radiator fins,56 lower radial buttress fins, full seven-bay roof machinery, AND ray-targeted new exterior hardware on actually visible fronts: each bay's main heat exchanger outer radial face gets a graphite vent cassette,13 raised vertical alloy/steel fins, horizontal ties, two gothic A-brace beams with apex pin, six clamp nuts and twin copper downcomers; each rim compressor outer face gets a second intake graphite bed,17 raised fins, two cross bars, four clamps and a copper feed hose/union. Front centre now shows mechanically detailed stacked grilles instead of plain housing walls.

Frozen v2 grey24 results: A sigma1 1.147 / sigma2 1.240 / coverage69.8% / flood.74; B1.324/1.533/coverage82.6% / flood.88; C.652/.673/coverage58.0% / flood.50; D geometry-only. FIRST time all three A/B/C absolute energy ratios and high-ref coverage pass; all still FAIL incremental quiet-tile flood (>.20); D evidence absent. Not accepted. Formal `rebuild/Engine07-Rebuild.blend` remains M09 interim. See iterations/M10.1-trial-grey-31.json and platform README for full provenance/numbers. This bundle supersedes trial28 for visual inspection only.

## Review composites (G6 evidence for human judgement, NOT signoff)

- review-2x2.jpg: frozen original reference / trial31 grey24 / trial31 colour24 / 32px structure heatmap (red missing,green covered). Provides like-for-like visual and quantitative semantic review; reviewer has NOT signed off.
- platform-heatmap.png: same native1833x1146 tile heatmap produced for scratch report31vis; script exited1 only when converting absolute scratch path relative to repo after heatmap was already written. Optical report JSON from report31 remains authoritative.

