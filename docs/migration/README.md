# Cambio de equipo

1. Anota versión, perfiles y herramientas con `brilliant --json doctor`. Guarda la rueda o revisión y su lock.
2. Crea una copia mediante `brilliant --approve export entorno.brl`. Transfiere por separado proyectos audiovisuales y documentos referenciados. No guardes la frase junto al archivo.
3. Prepara la misma versión con `uv sync --locked` y usa `uv run brilliant --home recuperado --approve import entorno.brl`. Usa una ubicación privada definitiva en vez de recuperado si ya la conoces.
4. Configura BRILLIANT_HOME con la ruta absoluta elegida. Comprueba doctor, projects list, skills validate y los reportes locales. Las rutas externas, incluidos registros de herramientas personalizadas, pueden requerir actualización. Configura credenciales y sincroniza los adaptadores en carpetas limpias.
5. Conserva el origen hasta confirmar los resultados. Para volver, selecciona de nuevo el almacén anterior con --home. Solo se admite actualmente el esquema 1.
