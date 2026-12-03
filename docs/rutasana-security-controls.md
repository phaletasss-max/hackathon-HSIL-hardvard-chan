# Seguridad de RutaSana — controles técnicos de demo

Alcance: entradas sintéticas predefinidas, sin datos reales, sin LLM externo. La API rechaza POST de más de 2048 bytes, tipos distintos a JSON, codificación comprimida y longitudes inválidas; cuenta bytes reales incluso sin Content-Length. Los errores no reflejan el cuerpo. No se almacenan ni registran entradas desde la aplicación. CSP para la interfaz, no-store, nosniff, no-referrer, DENY para frames y desactivación de cámara/micrófono/geolocalización. El límite no protege por sí solo contra saturación del proveedor, conexiones lentas ni ataques distribuidos.

| Riesgo | Control actual | Pendiente antes de piloto |
|---|---|---|
| Datos personales o secretos | IDs fijos en demo, errores genéricos, sin almacenamiento | Auditoría de logs de infraestructura, revisión legal y de minimización |
| Inyección / contenido hostil | JSON limitado, selección cerrada, textContent, enlaces allowlist | Evaluar RAG y prompt injection cuando exista LLM |
| Abuso de recursos | Límite de cuerpo y timeout cliente | Rate limit distribuido, cuotas, timeout servidor, autenticación de piloto |
| Confusión médica | Sin diagnóstico, alerta explícita simulada, abstención | Banco clínico independiente y supervisión habilitada |
| Dependencias | CI y permisos mínimos | Lockfile revisado, auditoría de vulnerabilidades, SBOM |
| Fuentes obsoletas | Catálogo versionado, revisión pendiente | Revisión por política pública y validación de vigencia |

No afirmar conformidad HIPAA/GDPR/Ley 29733 o seguridad clínica. No se realizaron pruebas de penetración de terceros ni despliegues. La revisión de la infraestructura corresponde a la fase previa al piloto.
