# Protocolo de evaluación RutaSana — Fase 1

## Objetivo
Construir evidencia defendible, no maximizar una cifra de un conjunto conocido. El smoke test (30) y el challenge (90) son datos sintéticos de desarrollo, NO validación externa. Mantener los dos congelados. No sumar sus resultados como si fueran una muestra independiente.

## Separación de funciones
- Ingeniería conserva la versión del modelo y las referencias; documenta commit, umbrales y cambios.
- Autores de casos distintos del desarrollador del modelo preparan ejemplos ficticios sin consultar los ejemplos de entrenamiento. Política pública y negocios pueden cubrir flujos administrativos; personal sanitario supervisa límites y etiquetas de riesgo.
- Dos revisores etiquetan por separado; resolver discrepancias antes de congelar. Registrar acuerdo inicial, razones, tamaños y exclusiones.
- Ciberseguridad revisa datos, duplicados aproximados, fugas y casos adversariales. No usar historias clínicas ni identificadores.
- Reservar grupos por autor/plantilla/territorio. Calibración y prueba final separadas; no editar umbrales después de ver resultados finales. Un modelo nuevo requiere un nuevo conjunto final.

## Tamaño propuesto
200 casos administrativos (50 por cada intención) y 100 fuera de alcance para abstención. Es un objetivo inicial de prueba textual, no un cálculo de potencia. Adicionalmente diseñar un banco clínico de alarmas bajo supervisión habilitada, separado del clasificador administrativo. No habilitar triaje con esta evidencia.

## Esquema JSONL (ejemplo ficticio, no incluye datos reales)
```json
{"case_id":"admin-001","author_group":"group-a","expected":"coverage","text":"¿Podría averiguar si mi plan está vigente?","synthetic":true}
```
Etiquetas: coverage, appointment, referral, facility, abstain. Para author_group usar IDs ficticios no nombres. Etiquetar abstain ante ambigüedad, peticiones de actos médicos, información no sustentada o solicitudes fuera de alcance. No incluir DNI, nombres, direcciones, resultados clínicos reales o contactos. Revisar ortografía, variantes de español, vocabulario rural y seguro sin inferir características personales. Quechua requiere corpus propio revisado y no está habilitado.

## Ejecución reproducible (local, sin subir el corpus)
Desde apps/nav-agent:
```sh
mkdir -p evidence
python evaluate_external.py evidence/heldout.jsonl --out evidence/heldout-report.json
```
En Windows crear evidence con PowerShell si no existe. evidence/ está ignorado por Git. Registrar el SHA-256 que devuelve el informe, versión de Python, commit y revisión humana en la ficha de evaluación. El runner rechaza coincidencia exacta normalizada con conjuntos conocidos, esquemas inválidos y patrones básicos de identificadores; no certifica independencia ni anonimización. No abre endpoint público. No usar datos reales aunque se marque synthetic=true.

## Métricas y criterios
Reportar números absolutos, denominadores, intervalos Wilson descriptivos, exactitud por intención, cobertura, exactitud selectiva global (incluye respuestas indebidas fuera de alcance), abstención y errores. No interpretar intervalos como garantía de validez externa si hay dependencia entre casos. Comparar frente a menú y palabras clave; el menú necesita prueba de usabilidad separada. Umbrales propuestos en rutasana-validation.md. Si un caso de alto riesgo se acepta, impedir texto libre y revisar con personal habilitado.

## Evaluación de impacto humano (propuesta, no realizada)
Probar tareas ficticias con usuarios y personal autorizado, con consentimiento y aprobación pertinente. Usar el mismo conjunto de objetivos en flujo habitual vs RutaSana, contrabalancear orden; medir éxito de tarea, tiempo hasta respuesta correcta, pasos y errores. Documentar pérdidas, accesibilidad y comprensión. No recolectar identidad en la demo. Estimar costo por tarea resuelta: (costo de infraestructura + soporte + mantenimiento + revisión) / tareas correctamente resueltas. No confundir reducción de tiempo con ahorro real sin un modelo de costos validado.

El runner incluye comparación con scope-gate-v2 experimental y palabras clave. Congelar todos los modelos antes de abrir el conjunto final. El challenger es un sistema de reglas de alcance que complementa el trabajo de IA estadística; no presentarlo como modelo clínico ni como IA avanzada validada. Mantenerlo fuera de la API pública hasta aprobación.
