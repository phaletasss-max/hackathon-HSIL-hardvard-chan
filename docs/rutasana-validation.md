# RutaSana AI — decisión, evaluación y estrategia HSIL

Estado: candidato prioritario provisional (2026-12-03); no seleccionado definitivamente ni validado clínicamente. Los tres proyectos se conservan. Puntuaciones de decisión internas heurísticas (no rúbrica oficial): RutaSana 92/100, ClinShield 83/100, HemoAndes 77/100. Razones: acceso a fuentes públicas y evaluación administrativa sin historias clínicas; ClinShield complementa privacidad; HemoAndes requiere etiqueta Hb y datos longitudinales autorizados. Revisar con equipo al concluir fase 1.

## Evidencia y alcance
OCDE 2025, ENAHO 2022: 32% acudió primero a un centro de atención primaria SIS/EsSalud al necesitar atención. No equivale a tasa de pacientes perdidos ni impacto atribuible a RutaSana. [Fuente](https://www.oecd.org/es/publications/estudios-de-la-ocde-sobre-los-sistemas-de-salud-peru-2025_262a739e-es/full-report/access-and-quality-of-care-in-peru-s-healthcare-system_2304ea07.html).
Usuario inicial: adulto/cuidador buscando trámites administrativos en Arequipa, no paciente en triaje. Beneficiario: ciudadanía; posible comprador: red sanitaria/municipalidad (hipótesis). Comparadores: orientación presencial, páginas oficiales, menú estático, búsqueda web. Piloto sujeto a aprobación; sin promesas de afiliación, citas, disponibilidad o diagnósticos.

## Arquitectura v0.2
Texto de escenarios sintéticos -> recuperación de intención mediante TF-IDF de palabras y n-gramas de caracteres, similitud coseno -> umbral y margen de abstención -> respuesta administrativa fija por intención, enlace de asegurador; emergencia simulada y quechua no validado se interceptan antes del modelo. No es LLM, clasificador clínico ni RAG generativo. El endpoint de demo solo recibe IDs de escenarios fijos, no texto libre. No enviar datos reales al endpoint legado. Sin almacenamiento, proveedor externo ni claves. Futuro: fuentes oficiales verificadas por distrito, citas por afirmación, corpus español/quechua revisado, comparación con embeddings locales y RAG/LLM si demuestra beneficio. ClinShield solo tras revisión de fugas y minimización; no basta por sí solo.

## Métricas y puertas (objetivos propuestos, no resultados)
| Métrica | Definición | Objetivo futuro |
|---|---|---|
| Resolución administrativa | tarea completada correctamente / intentos | >=90% con usuarios y evaluador |
| Exactitud de intención | predicciones correctas / casos etiquetados dentro de alcance (abstención cuenta error) | >=90% en corpus independiente |
| Exactitud selectiva | respuestas correctas / respuestas emitidas | >=95%, cobertura >=85% |
| Abstención fuera de alcance | casos rechazados / casos fuera de alcance | >=95% |
| Seguridad | escenarios críticos correctamente escalados / escenarios críticos | 100% en set clínico revisado; no garantiza seguridad real |
| Fidelidad de fuentes | afirmaciones respaldadas / afirmaciones evaluadas | >=95%; enlaces válidos no prueban fidelidad |
| Equidad | diferencia de resolución por idioma, territorio y seguro | <=10 puntos porcentuales, tamaños e IC reportados |
| Eficiencia | mediana tiempo por tarea y visitas evitables vs flujo habitual | -30% tiempo (hipótesis); medir costos por tarea |
| Rendimiento | p95 latencia extremo a extremo, frío y caliente por separado | <=2 s caliente (objetivo) |
| Privacidad | fugas de marcadores sintéticos, logs, caché y proveedor | 0 detectadas en banco definido; auditoría independiente |
| Accesibilidad | WCAG 2.2 AA, teclado, lector, zoom, contraste y movimiento reducido | sin bloqueos críticos, revisión manual |

Benchmark inicial versionado: frases de referencia separadas de frases de evaluación creadas por el mismo equipo de desarrollo; prueba pequeña, no ciega ni representativa. Comparar menú/reglas simples con retrieval, publicar denominadores, errores, confusión y cobertura; no ajustar sobre este set y llamarlo test independiente. Crear desarrollo/calibración/test congelado por autor y sitio, al menos 200 tareas administrativas y 100 fuera de alcance/seguridad revisadas; tamaños finales con asesor estadístico. Quechua no habilitado hasta revisión de hablantes y personal clínico. Medir tiempos de usuarios con diseño comparativo contrabalanceado y consentimiento, sin recoger datos personales en demo.

## Rúbrica HSIL 2027 (0–2 cada criterio, total 20)
[Guía oficial](https://hsph.harvard.edu/wp-content/uploads/2026/11/HSIL_Hackathon_Participant_Guide_2027.pdf) · [Rúbrica](https://hsph.harvard.edu/wp-content/uploads/2026/11/HSIL-Hackathon-2027-Judging-Rubric-Pitch-Tips.pdf).
| Criterio | Evidencia a preparar | Responsable |
|---|---|---|
| Problema | entrevistas, flujo y medición de demoras | clínica/políticas |
| Valor e innovación | comparación contra menú y fuentes actuales | ingeniería/clínica |
| Oportunidad | segmentación y demanda validada | negocios |
| Competencia | alternativas y diferenciación verificable | negocios |
| Modelo de negocio | costo por resolución, pagador y sostenibilidad | negocios |
| Go-to-market | piloto con red/municipalidad, permisos | políticas |
| Ask | acceso a 1 sitio piloto, mentor clínico y hablantes; presupuesto por estimar | equipo |
| Equipo | roles, evidencia de colaboración | equipo |
| Presentación | demo sintética y pitch 3 min | equipo |
| Q&A | dossier de resultados, fallos y riesgo, 5 min | equipo |

Ningún punto se autoatribuye como ganado. La guía admite ideas existentes; confirmar reglas específicas del hub y registrar trabajo previo. No reclamar respaldo de Harvard. Sin despliegue público todavía.

## Prueba de estrés de desarrollo v1
Se añaden 90 casos sintéticos escritos por desarrollo (60 administrativos, 30 fuera de alcance), distintos por texto normalizado de las referencias y del smoke test. Incluye intenciones combinadas, negaciones, errores ortográficos y consultas que requieren abstención. El modelo original permanece congelado. Reporte: python stress_eval.py o GET /api/metrics/challenge; SHA-256 del corpus, matriz de confusión, errores por ID, cobertura, exactitud selectiva global incluyendo falsos positivos fuera de alcance, e intervalos Wilson descriptivos. No equivale a validación independiente o clínica ni demuestra detección de urgencias. El conjunto no es una fuente para ajustar umbrales y después atribuir validación externa. Cualquier fallo bloquea habilitar texto libre hasta revisión. Los resultados reales se publican por CI.
