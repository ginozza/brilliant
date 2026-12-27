# Espacios de trabajo

[Búsqueda vectorial automática e aislamiento por raíz](vector-index.md)

Para añadir evidencia usa el cuaderno del proyecto. Por ejemplo, `brilliant research --space curso cite "Referencia 1" "Título" "Resumen propio"` y después `brilliant workflows run literature --project curso --brief "Contrastar evidencia" --source 1`. Sustituye 1 por el ID devuelto. Puedes repetir --source. Cada fuente incluye los primeros 700 caracteres, hasta cuatro notas y seis relaciones. Los documentos se tratan como material sin verificar. El estado partial indica recorte de contexto o una respuesta que alcanzó el límite de generación.

`brilliant projects create curso --type research --description "Revisión de literatura" --profiles research-lab productivity` crea documentación y registro. Usa `projects inspect curso` y `projects status curso paused` para consultar y pausar. Estados admitidos active, paused y archived. Los perfiles asignados deben estar instalados. La selección explícita sustituye la plantilla. Cada plantilla aporta instrucciones y perfiles sugeridos, no genera un repositorio completo.

Los espacios de datos se seleccionan explícitamente con --space en el grupo de dominio. Los archivos de vídeo, código y fuentes externas siguen en sus carpetas. Solo el mapa de símbolos se incluye con --repo. `brilliant workflows map .` muestra hasta 300 archivos fuente, 25 símbolos por archivo y omite archivos mayores de 250000 bytes. Python usa AST. Para otros lenguajes se buscan declaraciones textuales.
