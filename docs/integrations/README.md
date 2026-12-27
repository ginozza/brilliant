# Exportar y comprobar integraciones

Para la instalación global en Windows, consulta [Activar Brilliant en Codex](codex.md).

## Proyecto de un proveedor

Usa un directorio nuevo. Antes de empezar instala el perfil engineering. Los perfiles activos aportan instrucciones. Incluye de forma explícita cada skill que quieras exportar.

```sh
mkdir laboratorio
brilliant adapters list
brilliant adapters plan codex laboratorio --skill engineering
brilliant --approve adapters sync codex laboratorio --skill engineering
brilliant adapters validate codex laboratorio --skill engineering
brilliant --approve adapters rollback codex laboratorio
```

Revisa todo el contenido del plan antes de aprobar. Cada sync sustituye la selección anterior, incluidos los recursos que omitas. Conserva hasta diez instantáneas por destino y proveedor. Los archivos ajenos y los editados después de la sincronización bloquean el cambio. En caso de colisión, exporta a otra carpeta y combina a mano. Tras una interrupción abrupta revisa los archivos parciales antes de reintentar. La restauración no elimina carpetas vacías. Las instantáneas se asocian a rutas absolutas mediante una huella. En otra ruta exporta de nuevo en un árbol limpio.

Añade --mcp a plan, sync y validate para incluir el servidor remoto de documentación de OpenAI. Verifica antes de transmitir consultas. Solo en Claude, --hook configura un aviso fijo de sesión y deniega Bash, Write, Edit y WebFetch. Los exports de skills verifican la huella, rechazan archivos ejecutables y limitan recursos a texto. No se garantiza protección contra inyección de instrucciones. El cliente externo controla los permisos efectivos. Ver [matriz](../research/compatibility-matrix.md).

## Sondas de disponibilidad

```sh
brilliant integrations list
brilliant --approve integrations test ollama
brilliant --approve integrations connect ollama
brilliant --approve integrations disconnect ollama
```

Usa el servicio local ya iniciado o sustituye ollama por otro nombre de la tabla. Test hace una consulta GET al endpoint fijo mostrado en list. Connect registra el nombre si la respuesta cumple el contrato. Disconnect borra el registro local, sin revocar tokens. Para automatizar comprueba connected en el resultado JSON. Enabled indica registro previo y ready solo comprueba si existe la variable requerida. Estas sondas son independientes de la autenticación del cliente y de los flujos de otros módulos.

| Nombre | Preparación |
|---|---|
| github | Inyecta GITHUB_TOKEN desde un gestor de secretos. Usa un token personal con el mínimo acceso para consultar /user. |
| openai | Inyecta OPENAI_API_KEY con permiso de lectura de modelos para /v1/models. |
| n8n | Inicia una instancia local de confianza en 5678. Inyecta N8N_API_KEY con lectura de flujos. Comprueba quién controla el puerto antes de enviar la clave por HTTP local. |
| ollama | Sirve el API en loopback 11434. Comprueba etiquetas, sin descargar modelos. |
| comfyui | Inicia el servidor local en 8188. Comprueba estadísticas sin encolar trabajos. |

No introduzcas secretos en argumentos, memoria o archivos de proyecto. Los sondeos no siguen redirecciones y no usan proxies del entorno. Sin red directa o con servicios incompatibles aparecerá un diagnóstico de desconexión.
