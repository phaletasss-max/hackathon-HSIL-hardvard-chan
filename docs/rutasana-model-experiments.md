# Experimentos de motor RutaSana

## Champion v1 — producción de demo
TF-IDF de palabras y trigramas; umbral de similitud .24, margen .045. La web continúa con v1 y entradas predefinidas.

Smoke: exactitud administrativa 19/20, cobertura 19/20, abstención 10/10. Challenge de desarrollo: exactitud 50/60, cobertura 51/60, exactitud selectiva global 50/60, abstención 21/30, aceptación indebida 9/30. Estos resultados se obtuvieron en CI 47181702225 (corpus SHA-256 713c0e95a093c057a775510cae3f1ac10c0656abcdab7f244fb47c6069fd9602). Fallos: intenciones múltiples, solicitudes clínicas mezcladas con términos administrativos, garantías, seguro no sanitario, texto escaso.

## Challenger v2 — experimental, offline
Filtro de alcance por tópicos y acciones, exclusiones de solicitudes no admitidas y abstención ante ambigüedad. No es detector de síntomas ni modelo clínico. Se diseñó después de observar fallos del challenge, por lo que todo resultado en smoke/challenge es una regresión expuesta. No adoptar automáticamente ni modificar los conjuntos. No se cambia el backend de demo.

Ejecutar python compare_candidate.py desde apps/nav-agent. Reportar todos los denominadores y las regresiones, incluso si v2 empeora.

## Gate de adopción
No activar texto libre o sustituir champion hasta: revisión humana de límites; corpus separado y congelado, sin participación del diseñador del candidato en etiquetado final; exactitud y abstención independientes según rutasana-validation.md; revisión clínica y lingüística; pruebas de seguridad/privacidad. Los fallos de alto riesgo bloquean avance. Una exclusión léxica nunca garantiza seguridad clínica. Un candidato que mejora precisión a costa de cobertura debe reportar ambos valores.
