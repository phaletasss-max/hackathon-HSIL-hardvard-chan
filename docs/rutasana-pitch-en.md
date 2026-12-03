# RutaSana AI — three-minute pitch (working draft)

Audience: HSIL 2027 judges. Proposed narrative; not approved by the team. Do not claim real-world outcomes or a confirmed pilot.

## 0:00–0:35 — Problem
In Peru, health insurance is not the same as effective access to care. OECD analysis reports that in 2022 only 32% of Peruvians first sought care at a SIS or EsSalud primary care facility when they needed healthcare. Administrative navigation, language and fragmented information are barriers we plan to study in southern Peru. The 32% figure is not a direct measure of navigation failure or preventable visits.

## 0:35–1:10 — Solution
RutaSana AI is a research prototype for health system navigation. A person chooses an insurance route and a synthetic administrative scenario, receives a step-by-step explanation and a link to an official source. Our local intent retrieval engine can abstain. We prioritize privacy and human oversight. We do not diagnose, book appointments or verify coverage. Spanish is supported in the demo; Quechua requires language and clinical review.

## 1:10–1:45 — Live demo and evidence
Show SIS affiliation, then an explicitly simulated urgent case. Our initial developer-authored benchmark had 19/20 correct administrative intents. A harder 90-case challenge reduced this to 50/60 and exposed 9/30 out-of-scope false acceptances. An experimental scope filter reached 58/60 and 0/30 false acceptances on the same, already-seen challenge. This is regression evidence, not independent validation. The demo remains restricted to predefined cases. Our next gate is a separately authored 300-case evaluation, not a claim of clinical readiness.

## 1:45–2:20 — Value and implementation
We aim to improve successful administrative task completion and reduce time spent finding the right channel. We will compare against an ordinary information page and the existing navigation process. Our proposed pilot would involve a local health network or municipality, subject to agreement, legal/ethical review and clinical oversight. The approach is designed to be low-cost, but economic benefits are not yet measured.

## 2:20–2:45 — Team and sustainability
Engineering builds the system and evaluation; cybersecurity protects information and tests failure modes; public policy verifies routes and governance; business evaluates adoption and cost; nursing and medicine support safe workflow design under qualified supervision. We will investigate institutional sponsorship or service contracts, keeping patient-facing access affordable. No payer or partner is confirmed.

## 2:45–3:00 — Ask
We seek a pilot-site introduction, clinical and Quechua-language mentorship, and access to verified administrative documentation. With those inputs, we can test whether RutaSana improves access without creating new risks. Our goal is not more chatbot interactions, but better access to the appropriate official pathway.

## Demo checklist
- Use only synthetic examples. No external browsing of patient information.
- Show actual model output, official link, source review status, and abstention/urgent simulation.
- Open evidence panel and disclose the challenge limitations.
- Have screenshots and JSON artifacts available if network fails.
- Practice with a timer; script length and timing are estimates, not measured delivery.
- Confirm organizer rules, team details, partner status and final numbers before pitch.
- Source for 32%: OECD Peru Health System Review 2025; see rutasana-validation.md.
