# Gestión de habilidades

`brilliant skills search video` consulta perfiles, registro fijado y paquetes instalados. `brilliant skills install creator-studio` instala el perfil y su procedimiento. Las habilidades no instalan sus herramientas. Para una carpeta propia usa por ejemplo

```sh
brilliant skills create mi-guia --description "Revisar citas" --body "Contrasta cada afirmación con la página citada y registra divergencias."
brilliant skills scan mi-guia
brilliant --approve skills install mi-guia --sha256 HUELLA
brilliant skills validate
brilliant workflows run review --project taller --brief "Revisar citas" --skill mi-guia
brilliant --approve skills remove mi-guia
```

Reemplaza HUELLA con el SHA-256 obtenido después de leer personalmente el contenido. La revisión estática marca posibles ejecutables y patrones sospechosos. No garantiza seguridad. Para actualizar vuelve a escanear y usa `skills update RUTA --sha256 HUELLA` con --approve antes de skills. Se impide bajar de versión. El nombre del manifiesto determina qué instalación se modifica.

Se acepta SKILL.md con bloque YAML inicial, name, description y cuerpo, además de license, compatibility, metadata.version y metadata.requires. Este último es un texto JSON como `'{"engineering":">=1"}'`. Instala primero las dependencias externas, que requieren revisión independiente. Hay un límite de 32 MB por paquete. No se permiten enlaces. Brilliant no ejecuta scripts incluidos.

El registro fijado incluye `brilliant skills scan obsidian-markdown` y `brilliant --approve skills install obsidian-markdown`. Verifica el código de [esta revisión](https://github.com/kepano/obsidian-skills/tree/43d0e1faa2c671b07264cfd5e2406d6f5745eba5/plugins/obsidian/skills/obsidian-markdown) y sus términos. Para otras fuentes GitHub públicas usa como ruta `github:AUTOR/REPO@SHA_DE_40_CARACTERES/carpeta`. Se bajan solo archivos de ese subárbol y metadatos del árbol completo. Las cuotas anónimas de GitHub pueden bloquear la consulta. También se acepta una carpeta de un checkout inspeccionado localmente.
