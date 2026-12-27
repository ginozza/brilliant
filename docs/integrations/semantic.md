# Recuperación semántica y selección automática · 0.3.0

Desde 0.4.0 existe además un [índice privado por proyecto](../projects/vector-index.md) separado del catálogo descrito aquí.

Brilliant combina SQLite FTS5 con el modelo [multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small/tree/614241f622f53c4eeff9890bdc4f31cfecc418b3/onnx) cuantizado. Se verifican SHA-256 del tokenizador y los pesos. El índice local de 45 vectores de 384 dimensiones representa los flujos, su perfil, objetivos, vocabulario y especialistas. No indexa el código ni los archivos privados de cada proyecto. El servidor comparte ese catálogo entre proyectos y usa únicamente perfiles integrados instalados. Para navegar por código usa focus desde la carpeta correspondiente.

La consulta y los procedimientos se codifican con prefijos query y passage, media enmascarada y normalización L2. Si el resultado literal está a 0,009 o menos del mejor coseno se conserva el literal. Cuando falta un flujo literal se requiere un coseno mínimo de 0,82 para la ruta vectorial. El valor mostrado es la similitud, no una probabilidad de acierto. Ante un fallo de inferencia permanece la búsqueda léxica. La línea E5 + BM25 confirma la ruta híbrida. Son umbrales heurísticos. Una consulta ambigua sobre intención de compra se clasificó como presupuesto en una prueba.

## Configuración y alcance

Los hooks pasan el principio del mensaje a la búsqueda local, con límite de 1200 caracteres y 192 tokens del codificador. Se recuperan los criterios de hasta dos agentes y los pasos de la habilidad verificada. El cliente los recibe como contexto y decide cómo aplicarlos. No se crean procesos de subagentes autónomos. Los datos del mensaje no se guardan en el índice. El cliente puede enviar el contexto recuperado al proveedor que ya utiliza. El registro ~/.brilliant/hook-events.jsonl contiene hora, cliente, estado, milisegundos y uso semántico. Los ensayos manuales del hook también generan eventos.

- [Activar Brilliant en Codex](codex.md). El evento `UserPromptSubmit` de `~/.codex/hooks.json` requiere aprobación personal. La regla global solicita MCP como alternativa si falta el contexto automático.
- [Claude Code](https://code.claude.com/docs/en/hooks) usa UserPromptSubmit en ~/.claude/settings.json. En dos directorios temporales se observó la inyección del contexto, agente y habilidad en la petición real del cliente a un receptor local de prueba. No se pidió una respuesta a un proveedor.
- [Antigravity](https://antigravity.google/docs/hooks/?tab=ide) usa PreInvocation en ~/.gemini/config/hooks.json. Solo se inyecta cuando invocationNum es cero para evitar duplicados. La regla global sigue disponible. Hay que verificar con una sesión nueva del IDE.

## Reproducción y diagnóstico

En una instalación nueva sigue la [guía de integración](global.md). Tras preparar el entorno bridge y antes de probarlo, ejecuta desde PowerShell

```powershell
$py = "$env:LOCALAPPDATA\Brilliant\bridge\Scripts\python.exe"
& $py -I -m brilliant.semantic --download
& $py -I scripts\connect.py install --approve
& $py -I scripts\connect.py status
& $py -I scripts\check_bridge.py $py
& $py -I scripts\check_hooks.py
```

Repite la construcción del índice después de actualizar el catálogo. Sin --download solo usa pesos locales. Los archivos quedan en ~/.cache/brilliant/e5 y se reconstruyen en otra máquina. Las seis pruebas de check_hooks reproducen los eventos definidos en la configuración en dos carpetas por cliente. No prueban que la interfaz los invoque. Para comprobarlo inicia una conversación nueva en cada aplicación y escribe «Mi aplicación se cae al iniciarla». Después revisa los eventos recientes sin volver a ejecutar el ensayo.

```powershell
Get-Content "$HOME\.brilliant\hook-events.jsonl" -Tail 5
```

Busca el cliente correcto, la hora de la petición, state injected y semantic true. Un evento no acredita que el modelo haya seguido cada criterio. Una consulta irrelevante puede producir skip. Para retirar los hooks usa el identificador del respaldo de esta actualización con scripts/connect.py rollback, como indica la guía global.

## Verificación de activación en Windows

Desde la raíz de Brilliant ejecuta en PowerShell

```powershell
$py = "$env:LOCALAPPDATA\Brilliant\bridge\Scripts\python.exe"
& $py -I scripts\verify_clients.py . D:\brilliant
```

El diagnóstico pide hooks/list al servidor local de Codex en modo de lectura. Comprueba que el hook de usuario esté habilitado y sea de confianza. Para revisarlo abre /hooks en Codex CLI o Settings > Hooks en el escritorio. Selecciona únicamente el evento UserPromptSubmit que termina en -I -m brilliant.hook codex. La aplicación requiere revisión personal. En Antigravity inicia sesión y abre la carpeta del proyecto.

En una sesión nueva de cada cliente, con un proyecto que contenga código, prueba una petición normal como «Revisa posibles regresiones en el módulo de autenticación». Repite el diagnóstico. El registro solo cuenta eventos nuevos sin la marca de prueba. Comprueba la hora, state injected, semantic y skill verdaderos, roles y references positivos. Sin referencias, comprueba que la raíz sea reconocida y que haya documentos pertinentes. La primera búsqueda intenta preparar el índice durante 1,5 segundos antes de continuar en segundo plano. Antigravity acepta una única carpeta workspacePaths si omite cwd. Si hay varias carpetas sin ubicación inequívoca, no se comparten referencias. El evento confirma lo entregado al cliente, no la actuación del modelo ni la creación de subagentes.
