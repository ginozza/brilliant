# Índice local por proyecto · 0.4.0

La consulta del catálogo compartido sigue separada de los vectores de los archivos. Un evento de cliente con directorio de trabajo, el comando focus o index watch activa el observador para la raíz más cercana. Las raíces se detectan por .git, .hg, pyproject.toml, package.json, Cargo.toml, go.mod, pom.xml, build.gradle, composer.json o .brilliant-root. Para una carpeta de documentos sin manifiesto crea un archivo vacío llamado .brilliant-root. Los proyectos nuevos creados con projects create ya lo incluyen. Los proyectos anidados se tratan por separado. No se recorre todo el disco.

Cada proceso observa una sola raíz, vuelve a calcular huellas SHA-256 cada diez segundos tras terminar un recorrido y se cierra tras quince minutos de inactividad. Un evento nuevo renueva el plazo o reinicia el observador. Si el cliente termina el proceso hijo o el equipo se suspende, el siguiente evento reactiva el trabajo. Durante la primera construcción puede faltar contexto. Se descartan resultados con archivos eliminados o huellas distintas, incluso antes de actualizar el índice. No se reutilizan fragmentos de otros proyectos. Los cambios de un archivo regeneran sus vectores, sin recalcular los de los archivos intactos. La consulta index search sincroniza primero y espera la actualización.

En esta instalación de Windows puedes ejecutar desde una carpeta de proyecto

```powershell
$b = "$env:LOCALAPPDATA\Brilliant\bridge\Scripts\brilliant.exe"
& $b index status
& $b index search "cómo se valida la sesión"
& $b index watch
& $b index sync
```

Para otra máquina prepara el [entorno bridge](../integrations/global.md) y los [pesos E5](../integrations/semantic.md). Desde el repositorio usa uv run --extra bridge brilliant index search "consulta". La instalación mínima sin bridge no incluye las dependencias vectoriales.

El índice usa multilingual-e5-small en CPU, fragmentos de hasta 450 caracteres, similitud vectorial y coincidencias de ruta y términos. La puntuación es de ordenación, no una probabilidad. La CLI devuelve hasta cuatro fragmentos con rutas y ubicaciones. Los hooks añaden como máximo tres referencias sin texto de los documentos al contexto del cliente, que puede leer los rangos según sus permisos. Los flujos con --repo y focus también usan referencias. El servidor MCP de catálogo no acepta rutas privadas. El modelo externo puede recibir los nombres y lo que el cliente lea. Un hook requiere que el cliente lo permita. En Codex revisa /hooks.

## Privacidad y límites

Cada raíz tiene una base SQLite separada en ~/.cache/brilliant/projects fuera del repositorio y de los respaldos normales. La clave combina ruta canónica, identidad del directorio, versión del modelo y esquema. La base guarda vectores, huellas, rutas relativas y posiciones. No conserva el cuerpo de los documentos. Los vectores y nombres también son sensibles. Protege la cuenta local. Mover una carpeta crea una identidad nueva, sin retirar la caché antigua.

Se omiten enlaces, carpetas ocultas, dependencias comunes, ficheros ignorados por .gitignore y .brilliantignore, ciertos nombres sensibles y secciones con patrones de secretos. La detección es heurística. Las reglas se aplican por directorio y una exclusión de un padre prevalece. Para excluir datos privados añade patrones como private-data/ o **/clientes/** a .brilliantignore antes de abrir el proyecto. Un archivo .brilliant-off desactiva la indexación en esa raíz. No borra cachés existentes. Estos filtros se aplican al índice vectorial, no restringen el acceso independiente de otros programas o del mapa de símbolos.

Se admiten extensiones habituales de código, Markdown, texto UTF-8 y documentación hasta 512 KiB. Para DOCX se procesa el cuerpo principal y para PDF las primeras 100 páginas de texto, hasta 30000 caracteres por página. Límite de 5 MiB por documento binario. No hay OCR ni lectura de archivos cifrados. Los errores de extracción se contabilizan en el estado. En repositorios extensos el recorrido de huellas puede tardar más que el intervalo.

La prueba scripts/check_project_index.py usa dos carpetas homónimas, ejecuta el hook con entradas sintéticas y verifica el proceso en segundo plano sin lanzar una sincronización manual. No acredita que un cliente haya aceptado los hooks.
