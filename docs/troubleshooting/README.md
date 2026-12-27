# Diagnóstico

- Si falta el ejecutable usa `uv run --locked brilliant doctor` en el repositorio. Comprueba BRILLIANT_HOME y si ejecutaste init.
- Si un perfil no puede ejecutar un flujo, consulta profiles list y projects inspect. Debe estar instalado, activo y asignado al proyecto.
- Si una habilidad integrada desapareció, usa `brilliant repair`. Las modificaciones inesperadas bloquean la reparación para evitar sobrescribir cambios. Guarda los archivos e investiga antes de restaurar en una ubicación nueva.
- Ante un bloqueo espera a que termine el comando de render o inferencia. Solo se permite una operación por almacén. Una ejecución marcada running tras una interrupción requiere revisión del archivo y repetición manual.
- Consulta `brilliant logs` y `brilliant workflows history` para errores. Un proveedor sin credenciales se indica desconectado. Una respuesta de salud no garantiza acceso al modelo.
- Para fallos de vídeo usa `brilliant studio doctor`, comprueba FFmpeg y FFprobe en PATH y sigue la guía de Creator Studio.
- Si se interrumpió una instalación, repite el script con los mismos argumentos. Una instalación parcial con archivos distintos queda bloqueada. Conserva la carpeta e inicia con --home en otra ruta, o restaura una copia válida.
