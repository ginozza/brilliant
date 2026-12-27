# Programación y eventos

Las reglas se materializan al ejecutar `brilliant automation tick`. Programa este comando con una ruta absoluta al ejecutable mediante el Programador de tareas, cron o launchd, usando la misma cuenta y BRILLIANT_HOME. Para un espacio independiente usa `brilliant automation --space taller tick`. No hace falta un servicio residente. La programación crea tareas locales y no ejecuta comandos proporcionados por modelos.

Usa `brilliant automation on entrega "Revisar entrega"` y `brilliant automation emit entrega lote-001`. La clave evita duplicar el evento. Consulta `brilliant automation status` para verificar su procesamiento. Los envíos de webhooks requieren una orden aprobada por separado. Consulta [ejemplos y límites](../domains/README.md).
