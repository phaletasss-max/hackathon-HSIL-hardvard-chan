# Idea 02 — Priorización de tamizaje de anemia infantil

## Estado (2026-12-08)
Prototipo con datos reales, en `apps/anemia-predictor` (rama `feature-anemia`):
- **Pipeline:** ENDES 2020–2025 descargada de microdatos públicos (solo en local) y etiqueta OMS 2024 que reproduce exactamente las cifras del INEI.
- **Tabla de puntos:** 9 preguntas, validada en 2024–2025, con AUC 0,665 y 43,8 % de los casos hallados buscando al 30 %.
- **Web:** página con la evidencia y una calculadora.

Detalle en el [README](../apps/anemia-predictor/README.md) y en la [ficha del modelo](../apps/anemia-predictor/MODEL_CARD.md). La "Fase 0" sintética descrita abajo quedó reemplazada.

## Problema y evidencia
ENDES 2025 (INEI, cuadro 06.1A): 34,9% Perú, 40,4% Arequipa y 56,1% Puno en niños de 6 a 35 meses; 2024: 35,3%, 43,9%, 53,1% respectivamente. No extrapolar a todos los menores de cinco años ni confundir metodología anterior. [ENDES 2025](https://proyectos.inei.gob.pe/endes/2025/ppr/Informe_Indicadores_de_Resultados_de_los_Programas_Presupuestales_ENDES_2025.pdf#page=58); [MINSA RM 251-2024](https://www.gob.pe/institucion/minsa/normas-legales/5440166-251-2024-minsa); [Sala de anemia MINSA](https://sala-anemia.dge.gob.pe/).

## Solución y valor HSIL
Apoyo al equipo CRED para priorizar invitaciones de tamizaje de Hb, jamás sustituir pruebas o excluir niños. Modelo base regresión logística, comparador simple, posteriormente árboles si aportan valor. Definir momento índice (antes de Hb) y ventana objetivo (p.ej. 30 días, a acordar). Resultado: anemia confirmada mediante Hb bajo protocolo vigente por edad y ajuste de altitud validado por profesional. Beneficio: más casos detectados por capacidad disponible, menor demora y brecha territorial. Fase 0 aprende únicamente de etiquetas artificiales; no genera riesgo clínico individual.

## Datos
Microdatos ENDES con diccionario, ponderadores y licencia; HIS/CRED solo mediante autorización, acuerdo y evaluación ética. Edad en meses, peso kg, talla cm, sexo si necesario, distrito/UBIGEO agregado, altitud, lactancia, suplementación, variables maternas mínimas, fecha índice relativa; etiqueta Hb posterior, método de medición y ajuste. No DNI ni direcciones. ENDES transversal no demuestra predicción longitudinal CRED; evitar fuga de Hb, diagnóstico posterior y duplicados. No confundir peso/talla brutos con z-scores; evaluar según norma.

## Roles
Ingeniería: pipeline, ML y reproducibilidad; ciberseguridad: accesos, minimización y auditoría; negocios: costo por tamizaje y capacidad; políticas públicas: permisos y articulación CRED; enfermera/estudiante de medicina: definición de etiqueta, flujo y criterios con clínico habilitado.

## Validación y riesgos
Partición por niño/establecimiento y tiempo, evaluación externa rural/urbana, edad y altitud; sensibilidad, especificidad, AUPRC, calibración/Brier, intervalos, recall@capacidad y beneficio frente a priorización habitual. Sesgos de acceso, datos faltantes, medición y selección; nunca reducir oferta estándar. Umbrales y tolerancias definidos con personal clínico antes de evaluar. Sin afirmaciones de eficacia hasta validación prospectiva.

## Nombres candidatos
HemoAndes, HemoRadar, IronReach (marcas no verificadas). Logo: apps/anemia-predictor/logo.svg.
