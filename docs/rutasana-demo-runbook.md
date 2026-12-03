# RutaSana AI — preparación de demostración HSIL

## Antes de salir (local)
Desde apps/nav-agent, con Python 3.12 y dependencias instaladas:
```sh
python -m pytest -q
python benchmark.py
python stress_eval.py
python compare_candidate.py
python export_presentation.py
uvicorn index:app --host 127.0.0.1 --port 8000
```
Abrir http://127.0.0.1:8000/present?lang=en (o es) y la demo principal en otra pestaña. Guardar evidence/rutasana-pitch-en.html y evidence/rutasana-pitch-es.html en una carpeta local; comprobar que abren en modo avión. No requieren servidor, JS externo, fuentes o modelo remoto. Los enlaces oficiales, al abrirlos, sí requieren red. Son instantáneas del código ejecutado al exportar, no consultas en vivo.

## Recorrido propuesto de tres minutos
| Tiempo | Acción | Mensaje |
|---|---|---|
| 0–35 s | Problema en /present | Acceso no equivale a aseguramiento; dato OCDE contextualizado |
| 35–70 s | Solución y abrir demo | SIS / afiliación; pasos y procedencia |
| 70–105 s | Alarma explícita y evidencia | Abstención y resultados v1/v2; no detección clínica ni validación independiente |
| 105–140 s | Impact Lab | Cambiar supuestos; no confundir escenarios con impacto observado |
| 140–165 s | Equipo y sostenibilidad | Hipótesis de piloto y roles |
| 165–180 s | Próximos pasos y ask | Mentores, documentación y sitio piloto |

## Contingencia
1. Si no hay internet: usar servidor local; no abrir enlaces institucionales durante el pitch.
2. Si falla el servidor: abrir HTML exportado; declarar que es una instantánea, no un resultado en vivo.
3. Si el navegador falla: abrir capturas del artifact CI. No inventar métricas; verificar commit y fecha.
4. Si falla una prueba antes de la presentación, comunicar el límite y usar la última revisión verificada.

## Checklist
- [ ] Confirmar reglas, idioma y tiempos del hub; ensayar con cronómetro.
- [ ] Confirmar CI verde de la revisión presentada.
- [ ] Revisar enlaces y fuentes con el equipo.
- [ ] Tener copias locales del pitch, evidencias, imágenes y JSON.
- [ ] Verificar modo avión, proyector y zoom.
- [ ] No introducir información real, ni prometer diagnóstico, citas, cobertura o soporte quechua.
- [ ] No publicar en Vercel sin aprobación; no se ha confirmado piloto.

## Paquete portable con trazabilidad
Ejecutar `python demo_bundle.py` desde apps/nav-agent. Genera evidence/rutasana-demo.zip con dos HTML, benchmark, challenge, comparación, catálogo, supuestos de impacto y manifest.json (commit, estado limpio/sucio y SHA-256 por archivo). Los hashes verifican integridad, no autenticidad. Las capturas y performance.json se conservan en el artifact CI por separado. No distribuir como evidencia clínica. El ZIP es generado, no se versiona; el código sí.
