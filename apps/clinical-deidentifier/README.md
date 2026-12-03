# ClinShield — clinical text redaction

Librería local y API regex para campos etiquetados y patrones básicos. POST /redact solo con texto inventado. No garantiza anonimización.

**Solo investigación con datos ficticios. No introducir datos reales.** No se ha validado para uso clínico.

## Local (Python 3.12)
Desde `apps/clinical-deidentifier`:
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
  "text": "Nombre: Persona Ficticia\nDNI: 00000000\nDirección: Calle Inventada 123\nFecha: 01/01/2000\nNota: seguimiento simulado."
}
```
Librería: import redact from deidentifier (Python: from deidentifier import redact). Regex estándar sin transferencia externa; futuro NER local spaCy/Presidio con modelos y licencias revisados. El reporte no certifica cumplimiento.

## Vercel (futuro, no desplegado)
1. Importar este mismo repositorio como un proyecto nuevo e independiente.
2. Root Directory: `apps/clinical-deidentifier`. Framework: FastAPI (detección automática); sin build/output command personalizado. Mantener Python 3.12 y entrada index.py. No necesita servicios externos.
3. Configurar únicamente variables aprobadas del .env.example en el proyecto correspondiente; no subir el archivo .env. No se requieren claves para fase 0.
4. Habilitar protección de despliegues para demos internas cuando esté disponible. No utilizar datos personales. Confirmar cuotas, condiciones del plan y disponibilidad antes de publicar; el plan Hobby es para uso personal no comercial.
5. Tras desplegar, probar /health y /docs y el ejemplo anterior. Asignar dominio propio desde Settings > Domains; sugerencia `clinical-deidentifier.<dominio-del-equipo>` (no reservado). No configurar los otros proyectos en esta misma raíz.

Guía: https://vercel.com/docs/frameworks/backend/fastapi
Stack: Python (libre y portable), FastAPI (OpenAPI y despliegue serverless sin servidor propio), pytest (pruebas reproducibles). 
