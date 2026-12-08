# HemoAndes: priorizar la búsqueda de anemia infantil con datos ENDES

HemoAndes es una tabla de 9 preguntas (0 a 19 puntos) que ordena a quién buscar primero cuando un equipo de salud no alcanza a visitar a todas las niñas y los niños de 6 a 35 meses. Se construyó y se validó con microdatos públicos de la ENDES (INEI). No diagnostica y no reemplaza el dosaje de hemoglobina.

- Web: `index.py` (FastAPI). Muestra el problema, la calculadora, la tabla imprimible, la evidencia y los límites.
- Pipeline offline: `pipeline/` (descarga → unión → etiqueta → validación → entrenamiento). Corre en local y no se despliega.
- Ficha del modelo: [MODEL_CARD.md](MODEL_CARD.md).

## Estado (2026-12-08)

- **Rama:** `feature-anemia`, creada desde `develop`. El CI de GitHub está en verde y hay 16 pruebas.
- **Pendiente de despliegue:** falta apuntar el proyecto de Vercel a esta app; los pasos están en [Desplegar en Vercel](#desplegar-en-vercel).
- **Sin cambios:** RutaSana (`feature-rutasana-ai`, `feature-rutasana-trained-model`) y el proyecto `kuyay-care-clinical` siguen como estaban. No se borró nada.
- **Pendiente de revisión:** dos decisiones del equipo; ver [Decisiones pendientes del equipo](#decisiones-pendientes-del-equipo).

## Resultados (ENDES 2024–2025, datos no usados para construir la tabla)

| Estrategia para decidir a quién buscar primero | AUC | Casos hallados buscando al 30 % |
|---|---|---|
| **Tabla HemoAndes (9 preguntas)** | **0,665** (IC 95 % 0,657–0,674) | **43,8 %** |
| Gradient boosting con más variables | 0,673 | 44,3 % |
| Primero los más pequeños | 0,585 | 40,6 % |
| Según la anemia del departamento | 0,595 | 38,0 % |
| Al azar | 0,50 | 31,1 % |

- **Por nivel de prioridad**, la anemia fue del 55 % en prioridad alta (18 % de los niños), del 40 % en media (34 %) y del 24 % en habitual (48 %).
- **Dentro de cada departamento** el AUC es 0,641. Para anemia moderada o severa, el AUC es 0,69.
- **Límite principal:** la discriminación es moderada. En Puno el AUC es 0,55, así que allí conviene buscar a todos los niños.

### Cómo leer estos resultados

- **El límite está en los datos de encuesta, no en el algoritmo.** Un gradient boosting con más variables llega a 0,673. Añadir la anemia de la madre (RECH5) sube el AUC solo 0,01.
- **La tabla ordena mejor que cualquier regla simple, pero de forma moderada.** Sirve para decidir a quién buscar primero, no a quién dejar de tamizar.
- **Probabilidad:** la web no muestra una probabilidad individual. La anemia subió entre 2020–2023 y 2024–2025, así que el modelo la subestimaría unos 3 puntos. En su lugar muestra la prevalencia observada en cada nivel.
- **Siguiente paso propuesto:** un piloto retrospectivo con datos anonimizados de establecimientos (historial de hemoglobina y suplementación de HIS/CRED), con autorización y aprobación ética. Ahí es donde la priorización debería mejorar frente a esta línea base.

### Validación de la etiqueta

La etiqueta sigue la definición OMS 2024 / RM 251-2024-MINSA: ajuste por altitud desde 500 m, redondeado hacia arriba como lo hace el INEI, y cortes de 10,5 g/dL (6–23 meses) y 11,0 g/dL (24–59 meses).

- Coincide con la variable oficial `HC57A` en el 100 % de los niños de 2024 y 2025.
- Reproduce exactamente las cifras publicadas: Perú 35,3 % y 34,9 %, Arequipa 43,9 % y 40,4 %, Puno 53,1 % y 56,1 %.
- También da una serie 2020–2025 comparable que el INEI no publica: 30,4 %, 28,4 %, 33,5 %, 34,6 %, 35,3 % y 34,9 %.

## Ejecutar la web (Python 3.12)

Desde `apps/anemia-predictor`:

```sh
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1  ·  Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
uvicorn index:app --host 127.0.0.1 --port 8000
python -m pytest -q
```

Rutas:

| Ruta | Qué devuelve |
|---|---|
| `/` | La página |
| `GET /api/scorecard` | La tabla de puntos |
| `GET /api/evidence` | Las métricas agregadas |
| `POST /api/score` | El puntaje, a partir de 9 categorías; no acepta texto libre ni identificadores |
| `/docs` | La documentación OpenAPI |
| `/health` | El estado del servicio |

En producción solo se necesitan `fastapi` y `uvicorn`.

## Reproducir el análisis

Hace falta `requirements-pipeline.txt` (pandas, numpy, scikit-learn). Ejecutar desde `apps/anemia-predictor`:

```sh
pip install -r requirements-pipeline.txt
python -m pipeline.download   # ENDES 2020-2025 (CSV) -> data/raw, con SHA-256 en pipeline/manifest.json
python -m pipeline.build      # une RECH0, RECH1, RECH23 y RECH6 -> data/processed/children.csv
python -m pipeline.validate   # compara con las cifras publicadas -> pipeline/results/validation.json
python -m pipeline.train      # validación temporal -> pipeline/results/model_report.json y scorecard.json
```

`data/` está en `.gitignore`. Los microdatos (≈390 MB) no se suben a Git y no se sirven en la web; solo se publican la tabla de puntos y los resultados agregados (los subgrupos con menos de 100 niños o menos de 20 casos se omiten). Las coordenadas, los nombres de centros poblados y los códigos de distrito de la ENDES no se leen.

La ENDES 2018–2019 solo está en SPSS/DBF y con otros códigos de módulo, por eso el análisis empieza en 2020.

## Desplegar en Vercel

La app reemplaza a RutaSana en el proyecto de Vercel que hoy publica `kuyay-care-rutasana`. Pasos en el panel de ese proyecto:

1. **Settings → Build and Deployment → Root Directory:** `apps/anemia-predictor`. El framework es FastAPI (se detecta solo) y no lleva comandos de build. La versión de Python sale de `.python-version` (3.12).
2. **Settings → Environments → Production → Branch Tracking:** `feature-anemia`, o la rama que el equipo apruebe más adelante (por ejemplo, `main` tras el PR).
3. **Deployments → Create Deployment** con la rama `feature-anemia`, para publicar sin esperar un nuevo push.
4. **Settings → Domains:** renombrar el dominio. Lo decide el equipo.
5. **Comprobar:** abrir `/health` (debe responder `{"status":"ok"}`) y `/`, y completar las 9 preguntas de la calculadora.

No hacen falta variables de entorno ni servicios externos. Los microdatos no están en el repositorio, así que nunca llegan a Vercel; el despliegue solo lee `scorecard.json` y `pipeline/results/*.json`.

## Decisiones pendientes del equipo

1. **`scorecard.json` en Git.** CONTRIBUTING prohíbe subir "model artifacts", pero la web necesita la tabla de puntos. El archivo contiene solo puntos enteros, cortes y métricas agregadas, sin datos de ningún niño. Si el equipo no lo aprueba, la alternativa es copiar la tabla al código o publicarla aparte.
2. **Cortes de prioridad.** Prioridad alta es de 11 a 19 puntos y media de 8 a 10. Son provisionales: vienen de los percentiles 80 y 50 del entrenamiento y deben acordarse con personal clínico antes de usarlos en servicio.
3. **Integración.** Cuando se revise, abrir un PR de `feature-anemia` a `develop` y luego a `main`, según CONTRIBUTING.

## Privacidad y uso responsable

- La calculadora no pide nombres, documentos ni direcciones, y no guarda ni registra respuestas.
- Los encabezados de seguridad incluyen CSP estricta, `no-store`, `nosniff` y `frame-ancestors 'none'`. Los cuerpos POST se limitan a 1 KB de JSON.
- Es un prototipo de investigación, no un dispositivo médico. Antes de usarlo en servicio hay que validarlo con registros de establecimientos (HIS/CRED), con autorización y evaluación ética.
