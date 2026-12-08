# HemoAndes: priorizar la búsqueda de anemia infantil con datos ENDES

HemoAndes es una tabla de 9 preguntas (0 a 19 puntos) que ordena a quién buscar primero cuando un equipo de salud no alcanza a visitar a todas las niñas y los niños de 6 a 35 meses. Se construyó y se validó con microdatos públicos de la ENDES (INEI). No diagnostica y no reemplaza el dosaje de hemoglobina.

- Web: `index.py` (FastAPI). Muestra el problema, la calculadora, la tabla imprimible, la evidencia y los límites.
- Pipeline offline: `pipeline/` (descarga → unión → etiqueta → validación → entrenamiento). Corre en local y no se despliega.
- Ficha del modelo: [MODEL_CARD.md](MODEL_CARD.md).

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

1. En el proyecto de Vercel, en **Settings → Build and Deployment**, poner **Root Directory** = `apps/anemia-predictor`. Framework: FastAPI (detección automática), sin comandos de build. Python sale de `.python-version`.
2. En **Settings → Environments → Production → Branch Tracking**, poner la rama `feature-anemia`, o la rama que el equipo apruebe.
3. No hacen falta variables de entorno ni servicios externos.
4. Después de desplegar, probar `/health` y `/` y hacer un cálculo de prueba.

## Privacidad y uso responsable

- La calculadora no pide nombres, documentos ni direcciones, y no guarda ni registra respuestas.
- Los encabezados de seguridad incluyen CSP estricta, `no-store`, `nosniff` y `frame-ancestors 'none'`. Los cuerpos POST se limitan a 1 KB de JSON.
- Es un prototipo de investigación, no un dispositivo médico. Los umbrales de prioridad (20 % / 30 % / 50 % de la distribución de entrenamiento) son provisionales y deben acordarse con el equipo clínico. Antes de usarlo en servicio hay que validarlo con registros de establecimientos (HIS/CRED), con autorización y evaluación ética.
