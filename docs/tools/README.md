# Administrar herramientas

Desde un entorno inicializado, consulta la detección local y el plan específico del gestor.

```sh
brilliant tools list
brilliant tools doctor
brilliant tools inspect ruff
brilliant --approve tools install ruff
brilliant --approve tools update ruff
brilliant --approve tools doctor
brilliant --approve tools remove ruff
```

Sin aprobación, doctor busca archivos en PATH. Con aprobación ejecuta consultas de versión de herramientas conocidas. No prueba scripts CMD/BAT ni ejecutables personalizados. Verifica primero que confías en los binarios y su entorno. No confundir presencia de la CLI con acceso al servicio.

Los cambios por gestor afectan al sistema o a la cuenta, incluso si ya existía el programa. Inspecciona primero el comando. Ruff usa uv tool con versión fijada y update reinstala esa versión. FFprobe comparte paquete con FFmpeg. Al retirar uno se pueden perder ambos. WinGet, Homebrew y apt-get pueden solicitar permisos adicionales. Si falla, revisa la orden mostrada con el gestor directamente. Tras instalar, abre otra terminal si cambió PATH. Los elementos sin receta se gestionan desde el enlace source del manifiesto.

```sh
brilliant --approve tools register editor /usr/bin/vi
brilliant tools inspect editor
brilliant --approve tools remove editor
```

Cambia la ruta por un archivo real de tu equipo. Un registro personalizado es inventario local. Al retirarlo se conserva el archivo físico. Tras una migración actualiza estas rutas retirando el registro y registrando la ubicación nueva. Ver [catálogo](../research/tool-catalog.md).
