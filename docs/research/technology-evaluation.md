# Evaluación técnica

Consulta de fuentes primarias del 27 de diciembre de 2026. Las recomendaciones son de Brilliant.

## Inteligencia de ingeniería

| Objetivo | Evidencia del mantenedor | Criterio de selección |
|---|---|---|
| Orientarse | [Aider Repo Map](https://aider.chat/docs/repomap.html), [Repomix](https://github.com/yamadashy/repomix) | Preferir un índice de símbolos a incluir fuentes enteras. Revisar secretos antes de empaquetar. |
| Consultar sintaxis | [Tree-sitter](https://github.com/tree-sitter/tree-sitter), [ast-grep](https://github.com/ast-grep/ast-grep) | Parser incremental para indexar y búsqueda estructural para patrones. Revisar cambios con pruebas por lenguaje. |
| Resolver tipos | [LSP](https://microsoft.github.io/language-server-protocol/) | Requiere servidor por lenguaje. Útil cuando el nombre de un símbolo resulta ambiguo. |
| Seguir dependencias | [GitNexus](https://github.com/abhigyanpatwari/GitNexus), [Graphify](https://github.com/Graphify-Labs/graphify), [GraphRAG](https://github.com/microsoft/graphrag) | Probar en repositorios grandes. Recalcular al cambiar revisión, aislar índices y medir recuperación con preguntas conocidas. Buscar por similitud semántica solo si la búsqueda textual falla. |
| Calidad y seguridad defensiva | [CodeQL](https://codeql.github.com/docs/), [Semgrep](https://github.com/semgrep/semgrep), [Gitleaks](https://github.com/gitleaks/gitleaks), [Trivy](https://github.com/aquasecurity/trivy) | En CI de código propio separar análisis de flujos, reglas estáticas, detección de secretos y dependencias de contenedores. Revisar licencias y falsos positivos por separado. |
| Verificación de interfaz | [Playwright](https://github.com/microsoft/playwright) | Pruebas en navegadores aislados, artefactos privados y sin cuentas reales. Para una CLI comprobar salidas, códigos y archivos en directorios temporales. |

## Producción audiovisual

La generación sintetiza material. La composición determina el montaje y permite repetir una edición. Para composición usar [FFmpeg](https://ffmpeg.org/ffmpeg-filters.html) con filtros de escala, mezcla y subtítulos. [Remotion](https://github.com/remotion-dev/remotion) aporta composición React parametrizada. [MoviePy](https://github.com/Zulko/moviepy) encaja en procesos Python, [Manim](https://github.com/ManimCommunity/manim) en matemáticas, [Motion Canvas](https://github.com/motion-canvas/motion-canvas) en secuencias 2D y [Blender](https://www.blender.org/about/) en iluminación, física y 3D. Evitar instalar todos los motores. Elegir según material, coste de render y formato.

[ComfyUI](https://docs.comfy.org/development/comfyui-server/comms_routes) permite orquestar grafos de inferencia. Evaluar una versión concreta de [Wan](https://github.com/Wan-Video/Wan2.1), [LTX-Video](https://github.com/Lightricks/LTX-Video), [HunyuanVideo](https://github.com/Tencent-Hunyuan/HunyuanVideo) o [CogVideoX](https://github.com/zai-org/CogVideo) según pesos disponibles, modalidad de entrada, licencia, VRAM, resolución y duración. Compatibilidad experimental hasta renderizar el grafo exacto. Revisar cada nodo personalizado como código ejecutable. Alternativa sin GPU: importar planos autorizados. Las API de [imagen](https://developers.openai.com/api/docs/guides/image-generation/), [video](https://developers.openai.com/api/docs/guides/video-generation/) y [voz](https://developers.openai.com/api/docs/guides/text-to-speech/) dependen de cuenta, disponibilidad, tratamiento de datos y coste. Verificar vigencia antes de enviar material.

Para videos cortos, registrar objetivo, fuentes y derechos, escribir apertura y llamada final, cronometrar escenas verticales, importar planos y voz, limpiar ruido y normalizar, ajustar música autorizada bajo la narración y revisar transcripción de [Whisper](https://github.com/openai/whisper). Exigir consentimiento verificable y específico antes de clonar una voz. Comprobar legibilidad con zonas cubiertas por controles, duración, resolución, pistas y sincronía antes de dar por válido el archivo. En anuncios conservar respaldo de afirmaciones. En educación añadir citas y pausas. Para una serie, parametrizar una composición y validar cada registro por separado.

Mantener publicación bajo control humano. Evaluar requisitos de permisos de [TikTok](https://developers.tiktok.com/doc/content-posting-api-get-started/), [Instagram Reels](https://developers.facebook.com/docs/instagram-platform/content-publishing/) y [YouTube](https://developers.google.com/youtube/v3/docs/videos/insert). Para Shorts, comparar retención y vistas por cohorte y ventana con [YouTube Analytics](https://developers.google.com/youtube/analytics). No combinar tasas de distintas plataformas sin revisar sus denominadores.
