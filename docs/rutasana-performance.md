# Rendimiento y presupuesto web

CI mide HTTP real contra Uvicorn local, sin conexiones externas, con 5 calentamientos y 40 solicitudes secuenciales por endpoint. Reporta mediana, p95 (rango más próximo), máximo, bytes y número de observaciones. Los cinco endpoints son health, demo administrativa ficticia, benchmark, challenge y fuentes. La evidencia se guarda como performance.json junto a las capturas de Chromium en el artifact rutasana-browser-evidence. No se guardan consultas de usuarios.

El presupuesto de latencia p95 <= 2 segundos corresponde al futuro servicio caliente; los resultados de loopback NO demuestran el cumplimiento de esa meta en Vercel. No incluyen TLS, red, cold start, render ni concurrencia real. Para un despliegue futuro: medir regiones/red móvil, cold/warm por separado, concurrencia autorizada y tiempos de tareas humanas; informar hardware, versión y denominadores.

El informe también mide bytes de HTML/CSS/JS e imágenes locales (sin compresión HTTP). Objetivo de diseño: <=200 KB por imagen optimizada, GLB opcional <=1 MB inicial y fallback WebP. No reemplazar accesibilidad ni rendimiento por efectos 3D. La revisión visual de Blender sigue pendiente. No se ejecuta carga contra sistemas sanitarios oficiales.
