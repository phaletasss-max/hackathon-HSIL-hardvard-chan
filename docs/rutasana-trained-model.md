# RutaSana — modelo entrenado v1 (`rutasana-softmax-v1`)

Estado: **experimental, solo en rama/preview**. El texto libre sigue fuera de la demo pública preset-only hasta pasar los gates de [rutasana-model-experiments.md](rutasana-model-experiments.md).

## Qué es
Regresión logística multiclase (softmax) entrenada desde cero en Python puro con SGD y L2. Sin API externa, sin descargas y sin dependencias nuevas. El modelo no se guarda como binario en Git (regla de CONTRIBUTING): se reentrena desde `apps/nav-agent/corpus/` en el primer uso (≈1 s en CPU), de forma determinista (semilla fija).

- Entrada: pregunta libre (≤280 caracteres).
- Salida: `coverage` (¿tengo seguro?), `enroll` (¿cómo me aseguro?), `facility` (¿dónde me atiendo?), `appointment`, `referral` o `abstain`.
- Rasgos: palabras, bigramas, prefijos de 5 letras y trigramas de caracteres (tolera errores de escritura y falta de tildes).
- No genera texto: elige una intención y la respuesta sale de tarjetas oficiales (`answer_cards.py`) con URL, fecha de la página y estado de revisión. Así no inventa requisitos ni establecimientos.

## Flujo de `POST /api/ask`
1. `privacy_guard.py` borra DNI, teléfonos, correos, RUC, números largos, nombres tras "me llamo/soy…" y direcciones. Solo se devuelve el tipo borrado, nunca el valor. Las etiquetas `[DNI]`, `[NOMBRE]`… no llegan al modelo.
2. `safety_gate.py` desvía emergencias, preguntas de salud, manipulación del sistema y búsquedas de otras personas. Responde sin usar el modelo; para salud y emergencias muestra el 106 (SAMU).
3. El modelo predice la intención; si la confianza queda bajo el umbral, se abstiene y sugiere preguntas válidas.
4. Las tarjetas se eligen por intención, seguro (mencionado en el texto o elegido) y, para afiliación, por situación (independiente / en planilla).

Nada se almacena ni se registra. Respuestas con `Cache-Control: no-store`, cuerpo limitado por `request_guard.py`.

## Datos (sintéticos, autor: desarrollador)
| Archivo | Uso | Casos |
|---|---|---|
| `train-v1.jsonl` | Ajusta pesos | 275 (≈45 por intención, 60 fuera de alcance con negativos difíciles: "seguro de auto", "cita con el abogado", "referencia laboral") |
| `calibration-v1.jsonl` | Elige el umbral de abstención (máx. aciertos − 2 × errores) | 72 |
| `heldout-dev-v1.jsonl` | Solo reporte; estilo distinto (sin tildes, errores, jerga) | 120 |

Los tres conjuntos no se solapan entre sí ni con smoke v1, challenge v1 ni las referencias del motor v1 (test automático). Hiperparámetros fijados antes de mirar el held-out; no se ajustaron después. Tres frases se reemplazaron solo por duplicar conjuntos congelados.

## Resultados (calculados en `GET /api/metrics/model`, corpus SHA-256 en la respuesta)
Held-out del desarrollador, 100 administrativas + 20 fuera de alcance:

| Sistema | Intención correcta | Respondidas | Exactitud selectiva | Fuera de alcance rechazadas |
|---|---|---|---|---|
| Modelo entrenado v1 | 93/100 | 94/100 | 93/94 | 17/20 |
| Motor TF-IDF v1 (producción) | 41/100 | — | — | 17/20 |
| Palabras clave | 35/100 | — | — | 17/20 |

El motor v1 y las palabras clave no tienen la intención `enroll` (0/20 por diseño); sin ella, v1 acierta 41/80. **Esto no es validación independiente**: el mismo desarrollador escribió entrenamiento y held-out. Las 3 aceptaciones indebidas fuera de alcance son el principal riesgo a reducir.

## Cómo aprende (ciclo con revisión humana)
El modelo no aprende solo de lo que escriben los usuarios: eso exigiría guardar texto libre y no hay base legal ni revisión aprobada.
1. Recolectar preguntas reales en pruebas de usabilidad con consentimiento (sin datos personales) o feedback anónimo útil/no útil cuando exista almacenamiento aprobado.
2. Dos revisores etiquetan; se agregan a `train-v1` (o a un `train-v2` versionado).
3. CI reentrena y corre `tests/test_trained_model.py`: no solapamiento, determinismo y piso de regresión (exactitud ≥ 85 %, abstención fuera de alcance ≥ 75 %, exactitud selectiva ≥ 90 %).
4. Antes de afirmar desempeño: conjunto final independiente, escrito por otras personas del equipo y fuera de Git, según [rutasana-evaluation-protocol.md](rutasana-evaluation-protocol.md).

## Fuentes de las tarjetas
Páginas oficiales leídas el 2026-12-08 (gob.pe, essalud.gob.pe). Hallazgos que cambian lo que puede decir la demo:
- +Salud Seguro Potestativo (EsSalud): nuevas afiliaciones suspendidas hasta el 31/12/2027 según gob.pe; essalud.gob.pe/salud/ no lo menciona. La tarjeta lo advierte.
- SIS Para Todos y SIS Microempresas: el plan complementario figura vigente hasta el 31/12/2026. Revisar en enero 2027.
- Emergencias: SAMU 106 (gob.pe/1013).

## Siguiente paso: "¿Dónde me atiendo?" con datos reales
SUSALUD publica RENIPRESS en datosabiertos.gob.pe como CSV mensual (licencia Open Data Commons Attribution, ≈20 MB, con categoría, horario, teléfono y coordenadas). Plan: extraer Arequipa y Puno a un JSON versionado con atribución y filtrar por distrito, categoría y tipo. RENIPRESS no indica qué seguro acepta cada establecimiento; no inferirlo.

## Límites
No diagnostica, no hace triaje, no reserva citas ni garantiza cobertura. El gate de seguridad es léxico y puede fallar. Quechua no está habilitado. Requiere revisión clínica (textos de salud y emergencia), lingüística y de privacidad antes de cualquier uso público.
