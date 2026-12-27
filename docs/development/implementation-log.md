# Diario de ingeniería

## 2026-12-27 · Descubrimiento
Repositorio Git sin commits ni remoto. Windows, Python 3.11 a 3.14, Node 24, uv y FFmpeg detectados. Revisados Agent Skills, MCP, LangGraph, OpenAI Agents SDK, uv y Ollama. Dividido el trabajo por paquetes independientes y un contrato argparse. No se publicará ni se abrirán sesiones de terceros.

## 2026-12-27 · Construcción

Se eligió una CLI con núcleo Python, catálogo TOML, extensiones argparse y persistencia privada. Se incorporaron por separado el estudio, dominios y ecosistema. Se revisaron las siete investigaciones. El catálogo se validó tras corregir un identificador numérico. Las comprobaciones añadieron aislamiento entre proyectos y cuadernos, validación de paquetes, trazas de error y recuperación de archivos de habilidades tras interrupción.

## 2026-12-27 · Integración

- Se detectó y corrigió una diferencia de shutil.which en Python 3.11 y Windows. Se volvió a instalar la rueda fuera del árbol.
- Se validó exportar y revertir configuraciones sin modificar archivos del usuario. Se descargó una única habilidad desde una revisión exacta de GitHub en un almacén desechable.
- La compilación binaria de llama-cpp-python 0.3.38 falló al inicializar CPU. La compilación local de 0.3.16 con Python 3.12 funcionó. El primer modelo produjo una respuesta cortada. La implementación ahora indica partial cuando se recorta contexto o salida. El lanzador usa el proyecto editable para evitar una rueda antigua de la caché.
- Se midieron dos modelos pequeños y se conservaron los resultados, incluidos los fallos. Qwen devolvió dos respuestas completas en la prueba de relevo entre especialistas. La copia del modelo queda en la caché del usuario, fuera de Git y de los respaldos.
- El instalador PowerShell se ejecutó dos veces sobre el mismo almacén, seguido de retirada y selección personalizada. El almacén normal del usuario se inicializó con diez perfiles instalados y tres activos, sin crear proyectos de prueba ni importar datos.
- La suite final se ejecutó con BRILLIANT_TEST_REMOTION=1, BRILLIANT_CHROME apuntando a Chrome y BRILLIANT_MEDIA_PYTHON a un entorno con MoviePy 2.2.1 y Manim 0.19.0. Resultado de uv run pytest --cov=brilliant -q, 65 pruebas, cobertura del 83 %. Se construyó la rueda y se revisaron dependencias. Consultar PROJECT-STATUS.md para límites y siguientes pasos.

## 2026-12-27 · 0.2.0

Se añadió la consulta local FTS5 y BM25 de procedimientos integrados, un servidor stdio MCP con dos herramientas de lectura, búsqueda compacta de símbolos y reglas por usuario. Se adoptó MIT para el código propio y las habilidades integradas. Se comprobó el transporte desde otro directorio. Las entradas existentes de otros servidores se preservaron y la segunda instalación fue idempotente. Se guardaron copias privadas de los archivos previos fuera del repositorio. El servidor vive en almacenamiento interno para poder desconectar el SSD. Suite completa de Windows con bridge y motores de vídeo, 74 pruebas aprobadas y 83 % de cobertura. Consultar la guía global para actualización y reversión.

## 2026-12-27 · 0.3.0

Brilliant recomendó el flujo rag de ai-ml. Se verificaron extracción, índice de 45 × 384, respuesta MCP e inyección por separado. Se corrigió un bloqueo del servidor cargando ONNX antes del lector stdio. Suite completa de Windows con el extra bridge y motores de vídeo, 76 pruebas aprobadas. Se confirmó un resultado MCP real E5 + BM25 desde Codex. Se verificó el cuerpo de la petición de Claude Code contra un receptor local sin completar inferencia remota. Los comandos de los tres hooks pasaron en dos carpetas por cliente. No se infiere activación del IDE a partir de estas reproducciones.

## 2026-12-27 · 0.4.0

Se usó el flujo rag de Brilliant. Se implementó indexación por raíz y se corrigió la canonicalización de rutas cortas de Windows. Se verificaron el aislamiento de carpetas homónimas, los cambios del mismo tamaño y fecha, altas y bajas en segundo plano, exclusiones, documentos Markdown, PDF y DOCX y búsqueda en código. Se ejecutaron 80 pruebas con los motores opcionales habilitados y pasaron todas.

La prueba simultánea de las dos copias reveló que la CLI esperaba innecesariamente el bloqueo global. Se separó la ejecución de focus e index y se añadió una prueba de regresión. Las sincronizaciones concurrentes posteriores terminaron correctamente. La suite final alcanzó 81 pruebas aprobadas. En las dos raíces Claude Code incluyó automáticamente referencias de proyecto en una petición de prueba contra un receptor local, sin enviar datos a un proveedor externo.

## Verificación de clientes · 27 de diciembre de 2026

Se añadió diagnóstico nativo de confianza de Codex, distinción de eventos reproducidos y reales, selección de carpeta única en Antigravity y preparación inicial de índices pequeños. Pasaron las seis reproducciones de hooks con referencia, habilidad y dos roles, y 17 pruebas de recuperación e índices. Codex detectó el hook en las dos raíces sin errores pero en estado untrusted. Antigravity se encontraba en la pantalla de inicio de sesión. No se ha confirmado la inyección automática en sesiones reales de estos dos clientes.
