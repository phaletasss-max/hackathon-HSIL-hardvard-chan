# Contributing

- main: reviewed releases; develop: integration; feature-* branches from develop.
- Open PRs to develop, request a peer review, run each affected app's tests. Release through a reviewed PR to main. Do not force push.
- Conventional Commits: feat(nav): add fixture; fix(anemia): validate inputs; docs: update sources; test: add cases; chore: maintenance. One coherent change per commit.
- Use Python 3.12 virtual environments per app. No secrets, real patient information, private datasets, screenshots with IDs or model artifacts in Git, issues, telemetry or LLM prompts. Synthetic fixtures only.
- Clinical and policy review required for medical wording, dataset approval and safety gates. Cybersecurity review for new external services, permissions, logs and threats. Report security issues privately to maintainers, never with patient information.
- Record assumptions, source URL/date, model license and limitations. No unverified accuracy or compliance claims. Disclose prior work to the hub.
- Definition of done: tests, documentation, synthetic reproducibility, reviewer sign-off and rollback plan. Proposed branch protections and required checks must be configured by the owner.
