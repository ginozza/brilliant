# Instalación, actualización y retirada

Se recomienda uv 0.11.16. Instálalo mediante el [procedimiento oficial](https://docs.astral.sh/uv/getting-started/installation/) o con `python -m pip install uv==0.11.16`. Necesitas salida a Internet para obtener Python y paquetes durante la primera instalación. Los scripts admiten `--level minimal`, `standard`, `full` y `--level custom --profiles engineering automation`. Repetir añade y activa los seleccionados, sin eliminar los demás.

En Windows usa `.\install.ps1`. Si la política impide scripts usa `uv sync --locked --no-dev --python 3.13`, `.\.venv\Scripts\brilliant.exe init` y `.\.venv\Scripts\brilliant.exe doctor`. En macOS, Linux y WSL2 usa `sh install.sh`. No compartas .venv entre Windows y WSL. Puedes instalar una rueda privada con `uv tool install ruta/al/archivo.whl`. En ese caso la resolución de dependencias transitivas depende del índice. Para desarrollo usa `uv sync --locked`.

Para actualizar guarda la rueda o revisión actual y una copia cifrada. Cambia a la revisión revisada en un árbol limpio, ejecuta `uv sync --locked`, `uv run brilliant update` y `uv run brilliant doctor`. El comando update regenera habilidades de perfil desde la versión instalada. Para revertir usa la revisión anterior, sincroniza su lock y restaura la copia en un directorio nuevo. No se hace git pull automático.

`brilliant --approve uninstall` renombra el almacén completo y devuelve la ruta conservada. El código se mantiene separado. Quita la instalación con `uv tool uninstall brilliant-personal-os` si usaste uv tool. El entorno del repositorio se puede retirar eliminando solo su .venv tras verificar la ruta. Revierte antes los adaptadores que ya no necesites. Las herramientas externas conservan su instalación.

## Contenedor

`docker build -t brilliant-local .` y `docker run --rm -v brilliant-home:/home/brilliant brilliant-local init`. Repite con doctor en lugar de init. El contenedor básico no incluye FFmpeg, Node, clientes autenticados ni acceso al Ollama del host. El Dev Container prepara el entorno de desarrollo.
