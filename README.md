# Andean Health Lab — HSIL Hackathon 2027

> Provisional team name · Independent participant project · Arequipa, Peru

![License: MIT](https://img.shields.io/badge/license-MIT-blue) ![Status](https://img.shields.io/badge/status-research%20prototype-orange) ![Data](https://img.shields.io/badge/data-synthetic%20only-green)

Three independent research candidates for the [HSIL Hackathon 2027](https://hsph.harvard.edu/research/health-systems-innovation-lab/work/hsil-hackathon-2027-building-high-value-health-systems-leveraging-ai/), April 16–17, 2027, Arequipa hub (Universidad Católica de Santa María). RutaSana AI is the priority research candidate; final selection remains subject to evidence and team review. We are not affiliated with or endorsed by Harvard.

## Why southern Peru?

- INEI ENDES 2025: anemia in children aged 6–35 months was 34.9% nationally, 40.4% in Arequipa and 56.1% in Puno (WHO 2024 / RM 251-2024-MINSA methodology). The comparable 2024 rates were 35.3%, 43.9% and 53.1%. These are not estimates for all under-five children.
- INEI ENAHO Q4 2024: 91.4% of Peru's population had health insurance; coverage does not establish effective access. Navigation barriers and privacy risks are hypotheses to validate locally, not measured prevalence claims.
- Sources: [ENDES 2025 national release](https://www.gob.pe/es/institucion/inei/noticias/1392685-34-9-of-the-population-of-6-to-35-months-of-age-suffered-from-anemia-in-2025), [ENDES 2025 regional table 06.1A](https://proyectos.inei.gob.pe/endes/2025/ppr/Informe_Indicadores_de_Resultados_de_los_Programas_Presupuestales_ENDES_2025.pdf#page=58), [ENAHO](https://www.gob.pe/institucion/inei/noticias/1129447-mas-del-90-0-de-la-poblacion-del-pais-cuenta-con-algun-seguro-de-salud).

## Candidate tracks

| Track | Purpose | Intended value |
|---|---|---|
| ![Access](https://img.shields.io/badge/01-access-00897b) [Navigation agent](apps/nav-agent/) · [Design](docs/idea-01-nav-agent.md) | Grounded bilingual insurance and referral guidance | Less administrative friction, safer escalation |
| ![Prevention](https://img.shields.io/badge/02-prevention-b91c1c) [Anemia predictor](apps/anemia-predictor/) · [Design](docs/idea-02-anemia-predictor.md) | Prioritize CRED screening research | More timely screening, equitable outreach |
| ![Trust](https://img.shields.io/badge/03-trust-2563eb) [Clinical de-identifier](apps/clinical-deidentifier/) · [Design](docs/idea-03-clinical-deidentifier.md) | Redact identifiers with an evidence report | Safer secondary use and lower manual workload |

## Priority candidate — RutaSana AI

[Web demo and evaluation](apps/nav-agent/) · [Evidence and metrics plan](docs/rutasana-validation.md). ClinShield remains a future privacy component and HemoAndes remains a separate research candidate. No real patient data or clinical decision-making.

## Architecture and development

Each app is a standalone Python/FastAPI project with its own dependency manifest, environment example, tests, logo and local HTTP demo/API docs. Three Vercel projects can point to separate root directories. No cross-app imports or shared secrets. Python and FastAPI are free, portable and suitable for CPU-only prototypes; scikit-learn provides interpretable ML; regex plus later open-source NER minimizes external data transfer. LLM integration is deferred until privacy and clinical gates pass. See [contributing](CONTRIBUTING.md) and [roadmap](docs/roadmap.md).

## Roadmap (proposed)

| Phase | Window | Exit criteria |
|---|---|---|
| 0 — Foundations | Dec 2026 | Three documented bases, tests, data boundaries |
| 1 — Data and validation | Jan–Feb 2027 | Data permissions, interviews, baselines, safety metrics |
| 2 — MVP | Mar–Apr 4 | Select one candidate, validate and build independent demo |
| 3 — Pitch and demo | Apr 5–15 | English pitch, reproducible demo, risk review and rehearsal |
| Hackathon | Apr 16–17 | Comply with local hub rules; distinguish prior work from event work |

## Team

Engineering: architecture and ML; cybersecurity: threat modeling, privacy and security testing; business: sustainability and implementation economics; public policy: regulation and health system integration; nurse/medical student: clinical workflow and safety review with qualified oversight. Names and final ownership pending team approval.

## Responsible use

Research only. No real patient records, identifiers, medical decisions or clinical deployments. No automatic denial of care. Peru Law 29733 and DS 016-2024-JUS are design requirements; HIPAA/GDPR are reference frameworks, not compliance claims. Clinical validation, legal review and applicable hub/IP policies are required. MIT covers project code, not patient data or third-party assets.

## Nota

The repository name contains a known typo (“hardvard” instead of “harvard”). It is intentionally retained for compatibility with previously shared links.
