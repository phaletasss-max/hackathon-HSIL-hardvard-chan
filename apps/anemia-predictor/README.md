# HemoAndes — anemia ML baseline

Modelo de regresión logística con dataset artificial reproducible; POST /demo-score recibe únicamente un identificador de escenario ficticio. No es una herramienta de predicción clínica.

**Solo investigación con datos ficticios. No introducir datos reales.** No se ha validado para uso clínico.

## Local (Python 3.12)
Desde `apps/anemia-predictor`:
```sh
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt
uvicorn index:app --host 127.0.0.1 --port 8000
```
Abrir http://127.0.0.1:8000/docs (Swagger UI). GET /health para smoke test. En otra terminal: `python -m pytest -q`.

Ejemplo JSON sintético:
```json
{
  "synthetic": true,
  "scenario": "A"
}
```
El modelo aprende de una fórmula artificial, no de ENDES/CRED. scikit-learn: baseline interpretable y gratuito, ejecutable en CPU. Las probabilidades sintéticas no se pueden extrapolar a pacientes. No cargar datos reales ni modelos pickle externos.

## Vercel (futuro, no desplegado)
1. Importar este mismo repositorio como un proyecto nuevo e independiente.
2. Root Directory: `apps/anemia-predictor`. Framework: FastAPI (detección automática); sin build/output command personalizado. Mantener Python 3.12 y entrada index.py. No necesita servicios externos.
3. Configurar únicamente variables aprobadas del .env.example en el proyecto correspondiente; no subir el archivo .env. No se requieren claves para fase 0.
4. Habilitar protección de despliegues para demos internas cuando esté disponible. No utilizar datos personales. Confirmar cuotas, condiciones del plan y disponibilidad antes de publicar; el plan Hobby es para uso personal no comercial.
5. Tras desplegar, probar /health y /docs y el ejemplo anterior. Asignar dominio propio desde Settings > Domains; sugerencia `anemia-predictor.<dominio-del-equipo>` (no reservado). No configurar los otros proyectos en esta misma raíz.

Guía: https://vercel.com/docs/frameworks/backend/fastapi
Stack: Python (libre y portable), FastAPI (OpenAPI y despliegue serverless sin servidor propio), pytest (pruebas reproducibles). 
