# Idea 03 — Desidentificación de historias clínicas

## Problema y evidencia
El uso secundario de texto clínico para IA requiere reducir exposición de datos sensibles. ENDES 2025 reporta 34,9% de anemia entre 6–35 meses en Perú ([INEI](https://www.gob.pe/es/institucion/inei/noticias/1392685-34-9-of-the-population-of-6-to-35-months-of-age-suffered-from-anemia-in-2025)); ENAHO IV trimestre 2024 reporta 91,4% con seguro ([INEI](https://www.gob.pe/institucion/inei/noticias/1129447-mas-del-90-0-de-la-poblacion-del-pais-cuenta-con-algun-seguro-de-salud)). Son contexto de potencial uso secundario, NO tasas de digitalización ni fuga. Medir manualmente tiempo de redacción y errores con corpus sintético y luego autorizado. No se encontró una cifra oficial comparable de fugas clínicas.

## Solución y valor HSIL
Librería Python + API. Normalización, regex DNI/teléfono/correo/fechas y campos etiquetados, futuro NER español clínico adaptado al Perú, resolución de solapamientos, redacción irreversible y reporte de conteos sin texto original. No guardar mapeo. Revisión humana obligatoria; texto redactado no es necesariamente anónimo. Menor costo manual y habilitación de investigación segura. Integración futura previa a RAG de idea 01, en proceso local preferentemente.

## Datos
Historias sintéticas con anotaciones por span: nombre, DNI, dirección, fechas, teléfono, correo, IP, institución, profesionales y cuasiidentificadores. Casos de OCR, abreviaturas, nombres indígenas, texto sin etiquetas, fechas ambiguas y contexto reidentificable. Datos reales solo con base jurídica, autorización, control de acceso y evaluación ética. No publicar corpus clínico. Medir recall por tipo, precision, F1, tasa de documentos con fuga, utilidad clínica residual, tiempo, riesgo de enlace y revisión humana; objetivos acordados, no garantía.

## Roles
Ingeniería: reglas/NER/API; ciberseguridad: threat model, fuga, reidentificación y pruebas; negocios: costo y clientes institucionales; políticas públicas: Ley 29733, transferencias y gobernanza; enfermera/estudiante de medicina: utilidad clínica y anotación supervisada.

## Riesgos y cumplimiento
Falsos negativos, sobre-redacción, identificadores indirectos, registros de servicio y texto malicioso. Sin persistencia; salida no certificada; verificar inventario HIPAA Safe Harbor o Expert Determination cuando aplique y GDPR según jurisdicción. [DS 016-2024-JUS](https://www.gob.pe/institucion/anpd/normas-legales/6554453-n-016-2024-jus). Reporte técnico no equivale a conformidad legal. Antes de piloto: análisis de impacto, revisión legal y prueba independiente de reidentificación.

## Nombres candidatos
ClinShield, AnonMed, QuraSafe (validar marcas y significado). Logo: apps/clinical-deidentifier/logo.svg.
