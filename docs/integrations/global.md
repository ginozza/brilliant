# Brilliant en cada proyecto de Windows

Consulta primero [recuperación semántica](semantic.md). Desde 0.3.0 las reglas usan MCP como alternativa si el hook no aporta contexto. El instalador configura también los hooks globales.

El servicio de usuario se instala en %LOCALAPPDATA%\Brilliant\bridge. Funciona con el SSD desconectado. Es una instalación independiente del código fuente. Editar una de las copias de código no sincroniza la otra. Tras cambiar el código del servidor vuelve a ejecutar la instalación del entorno con los clientes cerrados.

## Uso en un proyecto

En Codex, sigue la [guía de activación y verificación](codex.md) para aprobar el hook de usuario después de instalarlo.

Inicia una sesión nueva en Codex, Claude Code o Antigravity. Las reglas globales solicitan una consulta breve a brilliant_context por tarea. La consulta usa FTS5 y BM25 sobre los flujos de perfiles instalados, sus especialistas y guías distribuidas. La respuesta devuelve un procedimiento de hasta 1200 caracteres. La herramienta brilliant_skill entrega solo una sección cuando se necesitan más instrucciones. Se verifican las huellas de las habilidades compartidas.

El catálogo transversal incluye los perfiles integrados instalados aunque no estén activos en la CLI. La activación de perfiles sigue controlando workflows run. El servidor comparte únicamente el catálogo integrado y la documentación empaquetada. No entrega proyectos, notas personales, perfiles personalizados, otras habilidades locales, registros financieros ni archivos arbitrarios. Las consultas no se guardan en un índice persistente ni se envían a una API por Brilliant. El cliente puede incluir consultas y resultados en su propia sesión con el proveedor.

El cliente aplica las instrucciones del especialista. No se lanzan subagentes por el mero hecho de seleccionar un rol. El servidor no tiene herramientas de escritura ni ejecuta comandos. Para navegar por código el cliente puede invocar focus en la carpeta de trabajo, con sus permisos habituales. El mapa es parcial, limitado a ocho coincidencias y 1100 caracteres. No es una búsqueda vectorial ni una garantía de ahorro. Consulta las [mediciones](../../benchmarks/context-windows.json).

Prueba desde la raíz de cualquier proyecto en PowerShell

```powershell
$b = "$env:LOCALAPPDATA\Brilliant\bridge\Scripts\brilliant.exe"
& $b recall "revisar código y regresiones"
& $b focus "auth middleware login"
```

Una comprobación conversacional es pedir «Usa brilliant_context para revisar las pruebas de este proyecto y dime qué roles recuperaste». Verifica que el cliente muestre la llamada real. Si MCP falta, la regla indica usar recall. Las reglas del proyecto y los permisos del cliente pueden limitar la ejecución. No se desactivan avisos de seguridad.

## Instalar o actualizar

Desde el directorio fuente, tras inicializar Brilliant con la ruta predeterminada y tener disponibles los clientes y uv, ejecuta en una terminal nueva

```powershell
$env:UV_PROJECT_ENVIRONMENT = "$env:LOCALAPPDATA\Brilliant\bridge"
uv sync --locked --extra bridge --no-dev --no-editable --python 3.13 --reinstall-package brilliant-personal-os
$py = "$env:UV_PROJECT_ENVIRONMENT\Scripts\python.exe"
& $py -I scripts\check_bridge.py $py
& $py -I scripts\connect.py install --approve
& $py -I scripts\connect.py status
codex mcp get brilliant
claude mcp get brilliant
```

Cierra esa terminal para dejar de usar el entorno alternativo. Las reglas se encuentran en ~/.codex/AGENTS.md, ~/.claude/rules/brilliant.md y ~/.gemini/config/rules/brilliant.md. Los servidores se registran en ~/.codex/config.toml, mediante claude mcp add en ámbito user y en ~/.gemini/config/mcp_config.json. En Antigravity abre MCP Servers y actualiza la lista. Si aparece una solicitud de confianza, revisa que la ruta corresponda al entorno local. No se instalaron configuraciones por repositorio.

El 27 de diciembre de 2026 se consultó la documentación oficial de [Codex](https://developers.openai.com/codex/guides/agents-md/), [MCP en Codex](https://developers.openai.com/codex/mcp/), [Claude Code](https://code.claude.com/docs/en/memory), [reglas de Antigravity](https://antigravity.google/docs/rules/?tab=ide) y [MCP en Antigravity](https://antigravity.google/docs/mcp/?tab=ide).

## Desactivar y restaurar

Las copias previas se guardan bajo %LOCALAPPDATA%\Brilliant\backups\ID. Son privadas y pueden contener configuraciones sensibles de tus clientes. No las publiques, sincronices ni incluyas en el repositorio. Para retirar solo esta instalación usa su identificador desde el directorio fuente.

```powershell
$py = "$env:LOCALAPPDATA\Brilliant\bridge\Scripts\python.exe"
& $py -I scripts\connect.py rollback --backup ID --approve
```

Se preservan servidores ajenos. Si las reglas cambiaron después de la instalación, revisa las diferencias antes de retirar el bloque. La retirada de los ajustes no desinstala el entorno de Python ni borra los datos de Brilliant.
