# RutaSana AI — Handoff visual para Blender y Codex

## Recursos
- apps/nav-agent/art/hero.webp: cubo médico, órbitas y nodos SIS/IA/Salud. Preview 320×180.
- apps/nav-agent/art/concept.webp: concept art de formulario y ruta sanitaria, explícitamente no interactivo. Preview 224×126.
- Ambos se generaron como referencias visuales, no como fotos ni capturas reales. Los previews son de baja resolución; reemplazarlos con los renders optimizados originales o Blender antes de presentación final.
- web_ui.py contiene HTML/CSS/JS funcionales; index.py sirve archivos por rutas fijas y CSP restringida al mismo origen.
- Flujo de demo: seguro → necesidad → ruta y fuente oficial. No abrir texto libre, no añadir pacientes reales ni prometer citas.

## Blender (trabajo futuro en IDE/local)
Recrear cubo con bordes biselados y cruz blanca, tres órbitas delgadas, nodos con señalización, luz suave esmeralda y fondo oscuro. Cámara 3/4, composición centrada adaptable, sin texto esencial incrustado. Paleta: #062c2c, #065d53, #087f71, #dcefe7, #f4f9f6. Exportar render 16:9 WebP (1280×720 recomendado, presupuesto 200 KB por imagen como objetivo). Para 3D real, exportar GLB/glTF con materiales y texturas comprimidas, presupuesto inicial 1 MB, validar en equipos de gama baja. Mantener imagen estática alternativa, evitar autoplay continuo y respetar reduced motion. No hay archivo .blend ni GLB todavía.

## Codex
1. Trabajar desde feature-rutasana-ai y abrir apps/nav-agent.
2. Conservar endpoints /api/demo y /api/metrics y sus tests; separar presentación de lógica.
3. Reemplazar art/hero.webp y art/concept.webp con assets finales y actualizar dimensiones HTML. No introducir fuentes externas o tracking. Si se incorpora WebGL, revisar CSP, bundle y fallback sin WebGL.
4. Ejecutar python -m pytest -q y python browser_smoke.py (instalar requirements-browser.txt y Chromium previamente).
5. Validar 390 px y escritorio, navegación por teclado, contraste, zoom, lector de pantalla y tiempos de carga. No declarar WCAG AA sin auditoría.
6. No desplegar Vercel ni cambiar dominio hasta autorización. Mantener fuentes y métricas calculadas, no cifras inventadas. No modificar los otros prototipos.

## Criterios de aceptación
Imágenes locales cargan sin errores, controles reales accesibles, panel de métricas sigue consultando API, no overflow horizontal, no regresiones, semántica clara entre concepto y demo real.

## Continuación local
Se agregó apps/nav-agent/design/blender/build_scene.py (escena procedural), su README y apps/nav-agent/AGENTS.md para Codex. El script requiere Blender 4.2+ y aún no se ha ejecutado ni inspeccionado el render. No se requiere Blender para ejecutar FastAPI. Los resultados generados se ignoran hasta revisión. El flujo web incluye pasos administrativos orientativos, reinicio y cancelación de respuestas obsoletas, con detalle técnico separado. La demo sigue siendo ficticia.
