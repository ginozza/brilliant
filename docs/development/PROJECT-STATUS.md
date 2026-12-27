# Brilliant · Estado de aceptación

## 0.4.0 · Índices por proyecto

Se verificó el observador local en Windows con dos raíces homónimas. La activación depende de los hooks o de focus. Ver [guía y límites](../projects/vector-index.md).

## 0.3.0 · Windows

[Estado y pruebas de recuperación semántica](../integrations/semantic.md). Verificados MCP desde Codex y el envío automático del contexto desde Claude Code en dos directorios. Pendientes aprobación de confianza en Codex y prueba nativa en Antigravity. Las secciones siguientes son históricas.

La versión 0.2.0 adopta la licencia MIT y añade el [servidor de consulta global](../integrations/global.md). En Windows se verificaron 74 pruebas con cobertura del 83 %, inicio MCP por stdio en un directorio ajeno, selección de roles, lectura de una sección y rechazo de rutas externas. La auditoría del conjunto de dependencias con el extra bridge no encontró vulnerabilidades conocidas. Se comprobó la configuración de los tres clientes y la conservación de sus servidores anteriores. Codex informa enabled y Claude Code informa Connected en ámbito de usuario. Falta confirmar la carga visual en Antigravity y observar la elección automática de herramientas en sesiones independientes. Las instrucciones no fuerzan la ejecución de subagentes.

## Historial de 0.1.0

Corte local del 27 de diciembre de 2026. Entrega privada utilizable en Windows. La aceptación completa de producción continúa abierta. No hay remoto Git ni publicación.

## Implementado y verificado

- Núcleo y CLI brilliant y pai. Datos privados, selección de perfiles, dependencia y conflicto, ampliación por manifiesto, memoria por ámbito y proyecto, notas con control de versión, mapas de código, evidencia seleccionada con citas, trazas y restauración cifrada.
- Diez perfiles, 40 especialistas, diez habilidades integradas y 45 procedimientos. Los 45 generan guías en pruebas. Los flujos con IA entregan propuestas de texto. Dos especialistas completaron review con inferencia GGUF real mediante ai.ps1. Las guías no equivalen a haber ejecutado el trabajo profesional de cada especialidad.
- Skill remota obsidian-markdown fijada a revisión y huella. Descarga, instalación, validación y retirada probadas en aislamiento. Dependencias externas requieren instalación explícita. Exportación de archivos y reversión en siete clientes y formato genérico.
- Vídeos reales de FFmpeg, Remotion, MoviePy, Manim, voz de Windows e ingesta de secuencias PNG. Finanzas en COP e informe HTML, modelo de negocio, embudo, cuaderno de investigación, PDF, bibliografía, tareas, exportación ICS, reglas y eventos. Consultas Crossref y página HTTPS probadas. Chromium local y receptor webhook local verificados.
- PowerShell Windows, instalación completa repetida, selección personalizada, actualización de perfiles, retirada, rueda instalada y retirada en Python 3.11, ejecución del núcleo en 3.13, inferencia en 3.12 y migración cifrada entre directorios. Se corrigió la detección de extensiones de Windows en Python 3.11.
- Última suite local con motores opcionales habilitados, 65 pruebas aprobadas sin omisiones, 83 % de cobertura de líneas. Ruff E9,F,I. pip-audit sin vulnerabilidades conocidas en dependencias de ejecución bloqueadas, npm audit sin avisos en estudio. No cubren programas del sistema, pesos, paquetes opcionales ni auditoría externa. Se probó rechazo de operaciones sensibles, rutas redirigidas, permisos, datos alterados, conflictos e interrupciones.
- [Comparación de dos modelos](../benchmarking/README.md) con 36 inferencias. No se demostró ahorro ni aumento de exactitud.

## En curso y límites conocidos

- Verificación pendiente en Linux, macOS, WSL2, Docker y Dev Containers. La matriz CI está escrita y no se ha ejecutado en GitHub. No hay firma de binarios ni publicación de versiones.
- [Compatibilidad de adaptadores](../research/compatibility-matrix.md) parcial. Los archivos se generan y validan localmente. Falta comprobar cómo los cargan los clientes autenticados. No hay control universal de permisos, hooks ni ejecución directa de los siete proveedores. MCP se configura mediante archivos. Ollama y chat completions local no se probaron en vivo.
- Pendientes Blender CLI, Whisper, ComfyUI, APIs de generación remota y cuentas reales de n8n y Activepieces. Motion Canvas entrega secuencias de imágenes. No hay editor propio, clonación de voz ni publicación automática. La integración de agenda usa ICS, sin sincronización bidireccional. Las reglas periódicas necesitan un programador externo.
- No se midieron retrabajo, mantenibilidad ni costes monetarios. No se ha probado la migración entre dos sistemas operativos físicos. El almacén activo requiere protección del sistema operativo. Los respaldos tienen límite de 128 MiB originales. No hay transacciones distribuidas entre SQLite y el sistema de archivos, aislamiento de scripts aprobados ni bóveda propia de credenciales.
- La instalación del modelo por descarga interna queda pendiente de ensayo desde caché vacía. Se verificó la descarga directa, huella y carga del mismo archivo, detección de alteración y reutilización de caché. El inicio de un binario servidor temporal fue bloqueado por la política local. Se usó una biblioteca compilada sin servidor.

## Próximas verificaciones

1. Ejecutar la matriz CI y el contenedor en hosts disponibles, con restauración de una copia de prueba y validación de rutas externas.
2. En cada cliente autorizado, probar una exportación aislada, consultar una instrucción, comprobar los permisos reales y revertir. Registrar versión y resultados.
3. Probar ComfyUI con grafo revisado, recursos autorizados y límites de coste. Repetir pruebas de calendario y webhook con cuentas de ensayo.
4. Ampliar la evaluación con tareas profesionales revisadas por humanos antes de recomendar un modelo o automatizar más acciones.

Consulta [instalación](../installation/README.md), [seguridad](../security/README.md) y [diario](implementation-log.md).
