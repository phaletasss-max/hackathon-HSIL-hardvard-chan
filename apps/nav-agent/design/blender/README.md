# RutaSana — Blender starter

This is a procedural concept, **not yet executed or visually verified in Blender**. Requires Blender 4.2+ with its built-in Python; no third-party add-ons, external downloads or patient data. Generates a new studio scene: rounded medical core, cross, luminous orbits, platform, camera and lights. It is a design base, not a pixel-identical reconstruction of the generated reference illustrations.

From apps/nav-agent:
```sh
blender -b -t 2 --python design/blender/build_scene.py -- --out design/output
# optional CPU render and GLB export:
blender -b -t 2 --python design/blender/build_scene.py -- --out design/output --render --glb --samples 32
```
Windows: replace blender with the full path to blender.exe if not on PATH. Add --render only when ready; the first command only saves the scene. Outputs: rutasana-hero.blend, optional rutasana-hero.png and rutasana-hero.glb. Re-running overwrites these named generated outputs in the chosen folder; use another --out to preserve a version. Generated outputs are ignored in Git; commit approved optimized web assets separately. Review render, mesh count, materials and GLB size before replacing the preview. Keep fallback WebP and reduced-motion behavior. Do not add WebGL to production before review.

Target visual: reference art in ../../art/. Palette and web constraints in ../../../../docs/rutasana-design-handoff.md. The current preview is independent of Blender.
