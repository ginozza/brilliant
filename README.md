# Brilliant

[Indexación automática de código y documentos por proyecto](docs/projects/vector-index.md)

[Recuperación vectorial y activación automática en los tres clientes](docs/integrations/semantic.md)

[Activar Brilliant en Codex y comprobar que funciona](docs/integrations/codex.md) · Cómo reconocer `Unnamed hook` en `/hooks` y verificar el RAG por proyecto.

Entorno personal de trabajo para Windows, macOS y Linux. Desde una terminal puedes combinar perfiles, organizar proyectos, usar especialistas con un modelo local, revisar gastos en COP y producir vídeos. Los datos se guardan por defecto en `~/.brilliant`. La CLI también responde a `pai`.

**Versión 0.4.0 · MIT** · [Estado y verificación](docs/development/PROJECT-STATUS.md) · [Seguridad](SECURITY.md) · [Decisiones](docs/decisions/001-local.md)

## Consulta global en Windows

[Conectar Codex, Claude Code y Antigravity](docs/integrations/global.md) con el servidor local de solo lectura. Desde el repositorio puedes probar `uv run brilliant recall "revisar código y regresiones"` y `uv run brilliant focus "bridge retrieval"`.

## Primer uso

Desde la raíz del repositorio, con [uv](https://docs.astral.sh/uv/getting-started/installation/) en PATH. No se requiere una cuenta. Los instaladores preparan Python 3.13 y un entorno local.

Windows PowerShell

```powershell
.\install.ps1 --level full
.\.venv\Scripts\brilliant.exe profiles list
```

Linux, macOS y WSL2

```sh
sh install.sh --level full
.venv/bin/brilliant profiles list
```

En adelante usa el ejecutable anterior en lugar de `brilliant`, activa el entorno o antepón `uv run --locked` a cada comando. La instalación completa incluye los perfiles. Cada herramienta externa se instala por separado. Para ver solo las opciones de un comando añade `--help`. Usa las opciones generales antes del grupo.

```sh
brilliant doctor
brilliant projects create taller --description "Revisión del repositorio" --profiles engineering research-lab
brilliant memory add "Priorizar pruebas de migración" --scope project:taller --source "Decisión de diseño"
brilliant workflows run explore --project taller --repo . --brief "Identificar pruebas y rutas de entrada"
brilliant --json workflows history
```

El archivo Markdown generado contiene un mapa de símbolos y una guía. Para obtener respuestas de un modelo consulta [inferencia](docs/agents/README.md) y ejecuta con `--approve` y `--infer`. Las herramientas de datos y render funcionan independientemente del modelo. Los especialistas no ejecutan comandos del sistema.

En Windows, con el modelo local descargado y el proyecto taller creado, prueba `.\ai.ps1 --approve workflows run review --project taller --brief "Revisa el contrato de migración" --infer`. En Linux y macOS usa `sh ai.sh` en lugar de `.\ai.ps1`. Consulta los [resultados medidos](docs/benchmarking/README.md) antes de confiar en las respuestas.

## Guías

- [Inicio](docs/getting-started/README.md) · [Instalación y actualización](docs/installation/README.md) · [Diagnóstico](docs/troubleshooting/README.md)
- [Perfiles](docs/profiles/README.md) · [Proyectos](docs/projects/README.md) · [Agentes](docs/agents/README.md) · [Habilidades](docs/skills/README.md) · [Memoria](docs/memory/README.md)
- [Herramientas](docs/tools/README.md) · [Adaptadores y servicios](docs/integrations/README.md) · [Matriz de clientes](docs/research/compatibility-matrix.md)
- [Finanzas, negocio, investigación, agenda y automatización](docs/domains/README.md) · [Vídeo](docs/studio/README.md) · [Programación](docs/automation/README.md)
- [Arquitectura](docs/architecture/README.md) · [Investigación](docs/research/ecosystem-landscape.md) · [Evaluación](docs/benchmarking/README.md)
- [Respaldo](docs/backup-and-restore/README.md) · [Migración](docs/migration/README.md) · [Límites de seguridad](docs/security/README.md)

Brilliant se distribuye bajo la [licencia MIT](LICENSE). Las herramientas, modelos y habilidades de terceros conservan sus propias licencias.
