# RutaSana — navigation agent

Web de investigación v0.2: interfaz responsive con visualización CSS 3D, demo interactiva y métricas computadas. El motor estadístico TF-IDF recupera intenciones administrativas de escenarios sintéticos; no interpreta síntomas, no traduce quechua ni conecta LLM. POST /api/demo acepta solo IDs predefinidos; GET /api/metrics muestra benchmark y comparación de reglas. POST /navigate es legado de Fase 0.

**Solo investigación con datos ficticios. No introducir datos reales.** No se ha validado para uso clínico.

## Ask Lab — modelo entrenado (experimental)
Sección #ask y POST /api/ask: pregunta libre → filtro de identificadores → filtro de seguridad → modelo softmax entrenado localmente (`trained_model.py`, corpus en `corpus/`) → tarjetas oficiales (`answer_cards.py`). Sin API externa ni almacenamiento. GET /api/metrics/model calcula las métricas. `python trained_model.py` imprime el informe. Solo en rama/preview hasta pasar los gates. Ver [ficha del modelo](../../docs/rutasana-trained-model.md).

## Local (Python 3.12)
Desde `apps/nav-agent`:
```sh
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt
uvicorn index:app --host 127.0.0.1 --port 8000
```
Abrir http://127.0.0.1:8000/ (web) o /docs (Swagger UI). Ejecutar python benchmark.py para obtener el informe JSON reproducible. GET /health para smoke test. En otra terminal: `python -m pytest -q`.

Ejemplo JSON sintético:
```json
{
  "synthetic": true,
  "district": "Arequipa",
  "insurance": "SIS",
  "language": "es",
  "urgent_example": false
}
```
Para probar alerta, usar urgent_example=true. Para quechua, el sistema se abstiene hasta revisión lingüística. El directorio no contiene IPRESS ni garantías de cobertura. LLM/RAG futuro: modelo abierto local o API con términos y privacidad aprobados, nunca datos reales en free tier.

## Vercel (futuro, no desplegado)
1. Importar este mismo repositorio como un proyecto nuevo e independiente.
2. Root Directory: `apps/nav-agent`. Framework: FastAPI (detección automática); sin build/output command personalizado. Mantener Python 3.12 y entrada index.py. No necesita servicios externos.
3. Configurar únicamente variables aprobadas del .env.example en el proyecto correspondiente; no subir el archivo .env. No se requieren claves para fase 0.
4. Habilitar protección de despliegues para demos internas cuando esté disponible. No utilizar datos personales. Confirmar cuotas, condiciones del plan y disponibilidad antes de publicar; el plan Hobby es para uso personal no comercial.
5. Tras desplegar, probar /, /health, /api/metrics y /docs y el ejemplo anterior. Asignar dominio propio desde Settings > Domains; sugerencia `nav-agent.<dominio-del-equipo>` (no reservado). No configurar los otros proyectos en esta misma raíz.

Guía: https://vercel.com/docs/frameworks/backend/fastapi
Stack: Python (libre y portable), FastAPI (OpenAPI y despliegue serverless sin servidor propio), pytest (pruebas reproducibles). 

## Validación
Ver [métricas y rúbrica HSIL](../../docs/rutasana-validation.md). El benchmark de 30 frases sintéticas de desarrollo no es independiente ni clínico. Las métricas se calculan al consultar /api/metrics. Los controles de alarma solo validan una bandera simulada. La interfaz emplea HTML/CSS/JS sin CDN, sin rastreadores ni dependencias frontend, con movimiento reducido y controles nativos. No publicar ni habilitar datos reales sin revisión.

## Dirección visual y transición a Blender/Codex

Las imágenes generadas son referencias conceptuales, no capturas de un producto clínico. Se incluyen vistas previas WebP pequeñas en art/hero.webp y art/concept.webp. La web las sirve localmente; los controles interactivos siguen siendo HTML y nunca están incrustados en una imagen. Para reemplazarlas con renders de mayor calidad, conservar nombres y rutas y actualizar las dimensiones intrínsecas en web_ui.py. Ver [handoff de diseño](../../docs/rutasana-design-handoff.md).

## Impact Lab
Sección #impact y POST /api/impact: simulador de valor administrativo y costo operativo con supuestos ficticios editables. No utiliza métricas de precisión como tasas de éxito ni afirma resultados de pacientes. Ver [modelo y fórmulas](../../docs/rutasana-impact-model.md).

## Presentación HSIL
Abrir /present?lang=en o /present?lang=es. python export_presentation.py genera dos HTML autocontenidos en evidence/ con resultados calculados por la versión local. Los vínculos oficiales requieren conexión solo si se abren. La exportación no es una API viva. Ver docs/rutasana-demo-runbook.md.

Para crear un ZIP portable de presentación con evidencia y hashes por archivo: `python demo_bundle.py`. Se genera en evidence/rutasana-demo.zip y queda incluido en el artifact CI junto a capturas y rendimiento.
