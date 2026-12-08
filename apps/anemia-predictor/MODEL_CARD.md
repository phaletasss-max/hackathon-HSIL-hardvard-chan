# Ficha del modelo: tabla de puntos HemoAndes v1 (`hemoandes-points-v1`)

## Uso previsto
- **Para qué sirve:** ordenar a quién buscar primero cuando el personal de salud no alcanza a visitar o llamar a todos los niños y las niñas de 6 a 35 meses. Ejemplos: búsqueda activa, seguimiento de quienes no tienen el dosaje al día, rutas de visita domiciliaria.
- **Quién lo usa:** personal de salud y actores sociales, con la tabla impresa o con la calculadora web.
- **Para qué no sirve:**
  - Diagnosticar anemia.
  - Decidir a quién no tamizar.
  - Reemplazar el dosaje de hemoglobina o el tamizaje universal que establece la norma.
  - Usarlo en niños menores de 6 meses o mayores de 35 meses.
  - Usarlo en servicio sin validarlo localmente antes.

## Datos
- **Fuente:** microdatos públicos de la ENDES 2020–2025 (INEI). Módulos 1629 (RECH0, RECH1), 1630 (RECH23) y 1638 (RECH6). Los hashes SHA-256 están en `pipeline/manifest.json`.
- **Población:** niñas y niños de 6 a 35 meses que durmieron en el hogar la noche anterior (HV103 = 1) y tienen hemoglobina medida (HC55 = 0). Los resultados se ponderan con HV005, y con HV005A en 2020.
- **Etiqueta:** anemia según OMS 2024 / RM 251-2024-MINSA. El ajuste por altitud es ⌈0,0056384·h + 0,0000003·h²⌉ g/L desde 500 m. Los cortes son 105 g/L (6–23 meses) y 110 g/L (24–59 meses). Coincide con `HC57A` del INEI en el 100 % de los casos de 2024–2025.
- **Partición temporal:**
  - Entrenamiento: 2020–2023, con 38 082 niños y prevalencia ponderada de 31,6 %.
  - Evaluación: 2024–2025, con 19 265 niños y prevalencia de 35,1 %. Esta partición se usó una sola vez para el informe.

## Modelo
- Regresión logística ponderada con L2 suave, convertida en puntos enteros (1 punto ≈ 0,2 log-odds).
- Variables:
  - Edad en bandas.
  - Sexo.
  - Altitud en bandas.
  - Región natural.
  - Educación de la madre.
  - Talla baja para la edad (z < −2).
  - Baño conectado a la red pública.
  - Electricidad.
  - Otro niño menor de 5 años en el hogar.
- Salieron de la tabla, por su coeficiente de entrenamiento (≈0 o de signo inverso una vez ajustadas altitud y región): área rural, orden de nacimiento, agua por red, piso de tierra y combustible sólido.
- La edad no es monótona: 6–11 meses suma 6, 12–17 suma 3, 18–23 suma 0 y 24–35 suma 2. El salto a los 24 meses refleja el cambio de punto de corte (10,5 → 11,0 g/dL), no un efecto biológico.
- Niveles de prioridad con cortes provisionales (cuantiles 80 y 50 del entrenamiento):
  - Alta: 11 a 19 puntos.
  - Media: 8 a 10 puntos.
  - Habitual: 0 a 7 puntos.

## Rendimiento (2024–2025, ponderado)

Los intervalos de confianza vienen de un bootstrap de conglomerados con 200 réplicas.

| Métrica | Tabla de puntos | Gradient boosting | Departamento | Más pequeños primero | Azar |
|---|---|---|---|---|---|
| AUC | 0,665 (0,657–0,674) | 0,673 | 0,595 | 0,585 | 0,502 |
| AUC dentro de departamento | 0,641 (0,632–0,650) | 0,648 | 0,500 | 0,587 | 0,504 |
| AUPRC | 0,495 | 0,522 | 0,413 | 0,433 | 0,358 |
| Casos hallados buscando al 10 / 20 / 30 / 50 % | 16,9 / 31,2 / 43,8 / 64,8 % | 17,2 / 32,1 / 44,3 / 66,2 % | 12,5 / 24,6 / 38,0 / 59,9 % | 14,2 / 28,8 / 40,6 / 57,1 % | 10,7 / 20,8 / 31,1 / 50,0 % |
| AUC para anemia moderada o severa | 0,691 | 0,705 | 0,602 | 0,643 | 0,509 |

- **Calibración:** la pendiente es 1,02. Sin embargo, la prevalencia predicha (31,8 %) queda 3,3 puntos por debajo de la observada (35,1 %), porque la anemia subió de 2020–2021 a 2024–2025. Por eso la web muestra la prevalencia observada por nivel y no una probabilidad individual.
- **Por subgrupo:**

  | Subgrupo | AUC |
  |---|---|
  | Urbano | 0,66 |
  | Rural | 0,63 |
  | Lima Metropolitana | 0,66 |
  | Resto de la costa | 0,65 |
  | Selva | 0,65 |
  | Sierra | 0,60 |
  | Arequipa | 0,64 (n = 630) |
  | Puno | 0,55 (n = 489) |

- **Prueba exploratoria descartada:** añadir la anemia de la madre (RECH5) sube el AUC solo 0,01. No se incluyó.

## Limitaciones y riesgos
- **Discriminación moderada:** muchos niños con anemia quedan en prioridad habitual. Usar la tabla para negar o retrasar el tamizaje causaría daño.
- **Datos de encuesta:** la ENDES es una encuesta transversal de hogares, no registros de CRED. Las relaciones pueden cambiar con el acceso a servicios, las campañas o el método de medición.
- **Zonas de prevalencia muy alta:** en Puno y en la sierra alta la tabla casi no distingue.
- **Equidad:** puntúan más los hogares sin servicios básicos y los de madres sin educación superior. Esto refleja el riesgo observado, pero puede reforzar estigmas si se comunica mal.
- **Antes de usarlo en servicio:**
  - Definir los umbrales con el equipo clínico.
  - Validarlo retrospectivamente con datos HIS/CRED anonimizados, con autorización y aprobación ética.
  - Hacer un piloto prospectivo con monitoreo de daños: niños con anemia en prioridad habitual.

## Reproducibilidad
`python -m pipeline.download && python -m pipeline.build && python -m pipeline.validate && python -m pipeline.train`, desde `apps/anemia-predictor` y con `requirements-pipeline.txt` instalado. El pipeline es determinista: la semilla es 2027.
