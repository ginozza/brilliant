# Licencias y controles de confianza

Consulta de fuentes primarias del 27 de diciembre de 2026. Las recomendaciones son de Brilliant.

El inventario es orientativo. Antes de redistribuir, vincular cada versión y archivo con su licencia efectiva, dependencias, avisos y condiciones de uso. Separar código, pesos, datos, servicios y activos. Conservar el texto de atribución requerido. No se concede licencia sobre material externo por mencionarlo aquí.

- [FFmpeg](https://ffmpeg.org/legal.html) puede cambiar de régimen según compilación y bibliotecas enlazadas. Registrar el resultado de ffmpeg -version y revisar códecs antes de distribuir.
- [Remotion](https://github.com/remotion-dev/remotion) publica condiciones propias. Verificar el uso previsto y el tamaño de la organización. [n8n](https://github.com/n8n-io/n8n) tiene términos específicos que requieren revisión antes de ofrecer un servicio.
- [Blender](https://www.blender.org/about/), [Penpot](https://github.com/penpot/penpot) y [ERPNext](https://github.com/frappe/erpnext) tienen regímenes distintos. Mantener integraciones mediante interfaces documentadas y excluir binarios de la distribución.
- [MCP](https://modelcontextprotocol.io/specification/latest) permite que otros procesos o servicios aporten herramientas. Inspeccionar destino, alcance, datos de entrada y efectos. Desactivar servidores innecesarios. Ni un manifiesto ni una firma garantizan que su comportamiento sea adecuado.
- Tratar scripts, hooks, Markdown, notebooks, nodos de ComfyUI y árboles Git como material no confiable. Revisar diferencias y ejecutar solo código autorizado en un entorno aislado. Leer los permisos efectivos del cliente [Claude](https://code.claude.com/docs/en/skills) al permitir una extensión.
