# Compatibilidad de proyecto

Consulta de fuentes primarias del 27 de diciembre de 2026. Las recomendaciones son de Brilliant.

Implementación parcial en los siete clientes. Las pruebas locales generan y validan los archivos previstos, verifican conflictos y revierten cambios. Queda pendiente probar la carga en cada versión autenticada del cliente. La columna MCP indica únicamente el destino que genera Brilliant con --mcp.

| Cliente y fuente | Instrucciones | Skills | MCP de proyecto |
|---|---|---|---|
| [Codex](https://developers.openai.com/codex/mcp/) | AGENTS.md | .agents/skills | .codex/config.toml |
| [Claude Code](https://code.claude.com/docs/en/skills) | CLAUDE.md | .claude/skills | .mcp.json |
| [Gemini CLI](https://geminicli.com/docs/cli/using-agent-skills/) | GEMINI.md | .gemini/skills | .gemini/settings.json |
| [Antigravity](https://antigravity.google/docs/skills/) | [AGENTS.md](https://antigravity.google/docs/rules/) | .agents/skills | sin exportar |
| [Cursor](https://cursor.com/docs/context/skills) | AGENTS.md | .cursor/skills | [.cursor/mcp.json](https://cursor.com/docs/context/mcp) |
| [Copilot CLI](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference) | .github/copilot-instructions.md | [.github/skills](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills) | .mcp.json |
| [OpenCode](https://opencode.ai/docs/skills/) | AGENTS.md | .opencode/skills | [opencode.json](https://opencode.ai/docs/mcp-servers/) |
| Genérico | AGENTS.md | .agents/skills | sin exportar |

Solo Claude admite aquí [hook](https://code.claude.com/docs/en/hooks) opcional de inicio con mensaje fijo y reglas de denegación. El perfil [Codex](https://developers.openai.com/codex/config-reference/) pide solo lectura al activar MCP. En los demás casos las instrucciones son consultivas. El operador establece los controles de cada aplicación. Revisar los ajustes de confianza antes de abrir un proyecto. No se escriben credenciales, modelos, sesiones ni ajustes globales.

Para verificar aceptación real, usar un directorio descartable por cliente. Revisar el plan, sincronizar, abrir el cliente, comprobar descubrimiento de la skill en su lista y realizar una tarea sin escritura. Si se habilitó MCP, comprobar el servidor en el inspector del cliente y consultar documentación pública. Revertir y comprobar desaparición de archivos generados. La detección de ejecutable depende de PATH. Un IDE puede estar instalado sin exponer CLI.
