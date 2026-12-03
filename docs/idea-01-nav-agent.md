# Idea 01 — Navegación sanitaria intercultural

## Problema y evidencia
ENAHO (INEI, IV trimestre 2024): 91,4% de la población tenía seguro. Cobertura no equivale a atención efectiva; demoras, trámites y barrera lingüística son hipótesis a medir con entrevistas en Arequipa y sur andino. [INEI](https://www.gob.pe/institucion/inei/noticias/1129447-mas-del-90-0-de-la-poblacion-del-pais-cuenta-con-algun-seguro-de-salud). No se atribuye una tasa de demora sin fuente.

## Solución y valor HSIL
Asistente conversacional de orientación administrativa, español y quechua (variante local revisada por hablantes). Distrito + aseguramiento SIS/EsSalud/privado + intención -> buscador de directorio y trámites oficiales con vigencia -> LLM restringido a fuentes -> respuesta con referencias; reglas de alerta independientes y salida urgente antes del LLM. No diagnostica, no prescribe, no decide elegibilidad. Reduce tiempo y visitas administrativas evitables, mejora experiencia y equidad. Medir resolución de tareas, minutos y visitas evitadas, fidelidad de citas, detección de casos de alarma y paridad lingüística. Fase 0 solo escenarios y alerta explícita; no traducción ni LLM activo.

## Datos y arquitectura
Directorios de IPRESS (RENIPRESS/SUSALUD), [SIS](https://www.gob.pe/sis), [EsSalud](https://www.essalud.gob.pe/), rutas de referencia verificadas por redes de salud, corpus bilingüe consentido o público licenciado, casos sintéticos de alarma y pruebas de comprensión. Campos: UBIGEO, seguro, servicio, fuente, fecha de verificación, idioma y texto aprobado. No DNI, nombre, GPS exacto ni historial. RAG con abstención; proveedor local o API solo con texto minimizado y evaluación contractual. Redacción local reutilizable de idea 03 solo tras validación.

## Roles
Ingeniería: API/RAG y evaluación; ciberseguridad: threat model, controles de inyección y fuga, privacidad; negocios: costo por consulta y adopción; políticas públicas: flujos SIS/EsSalud, fuentes y marco legal; enfermera/estudiante de medicina: escenarios de alarma y revisión con clínico habilitado; hablantes de quechua: revisión externa.

## Riesgos y criterios de salida
Alucinación, fuente vencida, traducción peligrosa, falsa tranquilidad, fuga a proveedor, conectividad. Escalación conservadora, respuestas de abstención, sin logs de texto, pruebas de negación y lenguaje indirecto. Propuesta: 100% escalación en conjunto crítico acordado (no garantía real); >=95% citas correctas en banco de prueba; medir comprensión por idioma; revisión humana previa a piloto. [Ley 29733 y reglamento DS 016-2024-JUS](https://www.gob.pe/institucion/anpd/normas-legales/6554453-n-016-2024-jus); HIPAA/GDPR solo referencias.

## Nombres candidatos
RutaSana, KawsayLink, AndeCare (validar significado, dominios y marcas). Logo: apps/nav-agent/logo.svg.
