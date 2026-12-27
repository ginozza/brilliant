# Herramientas y servicios

Consulta de fuentes primarias del 27 de diciembre de 2026. Las recomendaciones son de Brilliant.

La fuente de verdad de los comandos está en [registry.py](../../brilliant/ecosystem/registry.py). En cada host ejecutar **brilliant tools inspect NOMBRE**. Las matrices del sistema cambian según gestor y arquitectura. Los paquetes del sistema siguen el canal configurado por el usuario. Un gestor omitido requiere instalación manual. Los comandos afectan el equipo y pueden requerir privilegios.

| Clase | Inventario | Uso y dependencias |
|---|---|---|
| CLI y runtimes | git, rg, python, node, uv, ruff | Desarrollo y búsqueda. [Ruff](https://github.com/astral-sh/ruff/releases) fijado a 0.17.8 mediante [uv tool](https://docs.astral.sh/uv/guides/tools/). |
| Documentos | jupyter, quarto | Entorno Python para [Jupyter](https://jupyter.org/), kernel según lenguaje y formato para [Quarto](https://quarto.org/). |
| Multimedia | ffmpeg, ffprobe, blender, inkscape, gimp | Los dos primeros comparten paquete. Los demás son aplicaciones de escritorio. [FFmpeg](https://ffmpeg.org/ffmpeg-filters.html) depende de los filtros compilados. |
| Servicios y contenedores | ollama, n8n, docker | Comprobar por separado cliente, daemon, cuenta, espacio para imágenes y memoria de modelos. [Ollama](https://ollama.com/docs/api), [n8n](https://docs.n8n.io/api/authentication/). |
| API y nube | github, openai, comfyui, ollama, n8n | Diagnóstico de lectura. [API de GitHub](https://docs.github.com/en/rest/users/users), [servidor de ComfyUI](https://docs.comfy.org/development/comfyui-server/comms_routes). |
| MCP | [OpenAI Docs](https://developers.openai.com/resources/docs-mcp/) | Servidor remoto de documentación opcional en los adaptadores compatibles. |
| Biblioteca | [Remotion](https://github.com/remotion-dev/remotion/releases) | El historial consultado incluye v4.0.551. Usar la versión fijada por Studio y sus dependencias del proyecto. |

Para Windows se eligió [WinGet](https://learn.microsoft.com/en-us/windows/package-manager/winget/) desde PowerShell, para macOS [Homebrew](https://docs.brew.sh/Manpage) y para Linux/WSL con Debian [apt-get](https://manpages.debian.org/stable/apt/apt-get.8.en.html). Bash funciona como lanzador POSIX. [DNF](https://dnf.readthedocs.io/en/latest/) y [pacman](https://man.archlinux.org/man/pacman.8.en) quedan manuales por diferencias de nombres y repositorios. [mise](https://mise.jdx.dev/) simplifica múltiples runtimes en equipos que ya lo usan. El núcleo solo requiere Python y sus dependencias. Docker ayuda a reproducir pruebas de Linux y requiere verificar montajes, red y acceso GPU por separado.
