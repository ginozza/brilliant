# Selección de skills externas

Consulta de fuentes primarias del 27 de diciembre de 2026. Las recomendaciones son de Brilliant.

Según [Agent Skills](https://agentskills.io/specification), un directorio identificado por nombre contiene SKILL.md con cabecera YAML, nombre, descripción y cuerpo. Puede adjuntar scripts, referencias y recursos. Primero cargar descripción, luego instrucciones relevantes y finalmente recursos bajo demanda. Campos de compatibilidad, licencia y metadatos facilitan la evaluación. Los permisos efectivos dependen del cliente.

| Candidato a revisar | Selección y dependencia | Motivo para limitar la instalación |
|---|---|---|
| [Anthropic frontend-design](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md) | Diseño de interfaces con repositorio local | Revisar licencia específica por carpeta y evitar documentos privados. |
| [Addy Osmani](https://github.com/addyosmani/agent-skills) | Prácticas de ingeniería, raíz MIT | Elegir una tarea por flujo y evitar reglas duplicadas. |
| [Hugging Face](https://github.com/huggingface/skills) | Gestión de datasets, raíz Apache-2.0 | Separar cuenta, cuota y derechos del dataset. |
| [Remotion](https://github.com/remotion-dev/skills) | Reglas de composición React | Requiere motor y versiones de Node compatibles. Revisar licencia del motor aparte. |
| [n8n Expression Syntax](https://github.com/czlonkowski/n8n-skills/blob/main/skills/n8n-expression-syntax/SKILL.md) | Consultar sintaxis en entorno aislado, raíz MIT | No entregar claves de producción. |
| [Obsidian](https://github.com/obsidianmd/obsidian-skills) | Markdown y enlaces de bóveda, raíz MIT | Probar sobre notas públicas. |
| [OpenHands](https://github.com/OpenHands/OpenHands) | Extensiones y ejecución delegada | Evaluar aparte su runtime y aislamiento. |
| [Superpowers](https://github.com/obra/superpowers/blob/main/skills/systematic-debugging/SKILL.md) | Depuración sistemática, raíz MIT | Mantener reproducción mínima antes del cambio. |
| [Ponytail](https://github.com/GrabbyGrabby/ponytail/blob/main/docs/agent-portability.md) | Revisar simplificación y portabilidad | No trasladar ajustes propios del host de forma automática. |
| [Graphify](https://github.com/Graphify-Labs/graphify/blob/v8/graphify/skill-pi.md) | Consulta de grafos previamente indexados | Revisar vigencia del índice y distribución del código. |

Estas son candidatas de terceros. La instalación predeterminada usa instrucciones de Brilliant. [skills.sh](https://skills.sh/docs) sirve para descubrimiento. Antes de instalar, identificar dueño y commit, inspeccionar diferencias, licencia de cada recurso, requisitos y llamadas externas. Excluir componentes sin derechos claros. Registrar huella, reproducir en entorno aislado y volver a evaluar con cada versión. Un ranking o una alerta ausente no acredita integridad. Ver [gestión local](../skills/).
