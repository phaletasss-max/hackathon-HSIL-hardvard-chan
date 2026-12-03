# Impact Lab — modelo de valor sanitario y económico

## Objetivo
Comparar dos escenarios hipotéticos de orientación administrativa. No son predicciones clínicas, resultados observados, ingresos, visitas evitadas ni pacientes únicos. No usar datos personales. La tasa de éxito representa tareas administrativas correctamente resueltas, no exactitud de intención del modelo.

## Supuestos editables
N = tareas administrativas intentadas al mes; p0/p1 = porcentaje correctamente resuelto por el flujo habitual/propuesto; t0/t1 = tiempo medio en minutos por tarea intentada (incluye fallos); C0/C1 = costo operativo mensual total en PEN atribuible al mismo volumen y alcance. Incluir soporte, personal, infraestructura y revisión al estimar costos reales. Valores de ejemplo (1000, 60%, 75%, 20, 14, S/300, S/500) son inventados para mostrar cálculo y no estimaciones del sistema peruano.

## Fórmulas
- Resoluciones esperadas: N × p / 100. Diferencia: N × (p1 − p0)/100.
- Horas por mes: N × t / 60. Horas liberadas: N × (t0 − t1)/60; pueden ser negativas.
- Reducción de tiempo: 100 × (t0 − t1)/t0.
- Costo por tarea resuelta: C/(N × p/100). Si cero tareas resueltas, no definido.
- Costo incremental: C1 − C0. Un valor positivo significa mayor gasto. No monetizar horas ni sumar horas liberadas a ahorro de caja. El simulador no calcula ROI, impacto clínico o causalidad.
- Redondeo decimal a dos decimales HALF_UP solo al mostrar; no usar valores redondeados para cálculos posteriores.

## Validación futura
Medir p y t mediante tareas comparables contrabalanceadas con usuarios voluntarios, revisión de resultado correcto y aprobación pertinente; costos con responsables institucionales; sensibilidad por escenarios y tamaños de muestra. Reportar incertidumbre y sesgos. No extrapolar a población regional sin datos de adopción. Ningún dato del benchmark NLP alimenta automáticamente el simulador.

API POST /api/impact, cuerpo JSON de números enteros acotados y synthetic=true, sin persistencia. La interfaz es una herramienta para el equipo y el jurado, no un formulario para pacientes.
