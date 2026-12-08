# Codex instructions — RutaSana AI

Scope: apps/nav-agent only. Start from feature-rutasana-ai (or the latest reviewed develop branch if merged). Check git status and preserve user changes. Keep commits small, Conventional Commits; no push to main or deployment without team authorization.

## Non-negotiables
- Research demo, synthetic preset IDs only; never add patient records, DNI, medical free text, logging of input, tracking, or external AI calls without approved design and review.
- Keep /api/demo, /api/metrics and /health contracts stable. Do not change benchmark labels to improve scores. Report limitations and actual computed results, not aspirational metrics.
- No diagnosis, triage, medication advice, booking or coverage guarantees. Explicit simulated urgency and unvalidated Quechua must bypass model; never fake language support.
- Preserve local assets, same-origin requests, CSP, no-store and safe textContent rendering. No innerHTML with external data.
- Keep accessible native controls, large targets, keyboard focus, readable contrast, reduced motion, 390px layout and non-WebGL fallback. Separate patient-facing steps from research evidence.
- Do not touch anemia-predictor or clinical-deidentifier without a separate scope.

## Run
Python 3.12, from apps/nav-agent:
```sh
python -m pip install -r requirements.txt -r requirements-dev.txt
python -m pytest -q
python benchmark.py
uvicorn index:app --host 127.0.0.1 --port 8000
```
For browser tests: install requirements-browser.txt, run python -m playwright install chromium, then python browser_smoke.py. CI saves screenshots and benchmark JSON.
For Blender: design/blender/README.md. Generated art is a reference; build_scene.py is a local starter, not yet visually verified. Do not execute rendering automatically in CI. Preserve low-resource fallback. Read ../../docs/rutasana-design-handoff.md and ../../docs/rutasana-validation.md.

## Next scope
Use Blender locally to refine the hero, optimize asset sizes, validate mobile and keyboard flows, and build a reviewed independent evaluation corpus. No Vercel projects or domains yet. Keep the README's research status honest.

Challenge benchmark: python stress_eval.py. Keep stress_cases.py v1 frozen; do not tune the original model on that set or label results independent. Any subsequent candidate must use a separately authored calibration and held-out evaluation set. The public demo must remain preset-only until clinical, linguistic and privacy gates pass.

Offline evaluation: read ../../docs/rutasana-evaluation-protocol.md and ../../docs/rutasana-model-experiments.md. Use python compare_candidate.py for exposed regression comparisons. The experimental scope-gate-v2 is not the production demo; preserve that boundary. Candidate reports are saved by CI. No model may claim independent validation before human provenance review.

Trained model (feature-rutasana-trained-model): rutasana-softmax-v1, free text via /api/ask, experimental and preview-only. Retrain only from versioned synthetic corpus files; never ship a binary model; keep train/calibration/held-out disjoint from each other and from frozen sets; never tune on held-out; keep the regression floors in tests/test_trained_model.py. No external AI calls. See ../../docs/rutasana-trained-model.md.

Presentation: /present?lang=en or es. Run python export_presentation.py for standalone HTML. Metrics are computed; offline snapshots must not be misrepresented as live calls. Keep the clinical and independent validation caveats visible.
