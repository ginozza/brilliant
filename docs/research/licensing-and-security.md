# Licenses and Trust Controls

Primary sources consulted on December 27, 2026. Recommendations are by Brilliant.

This inventory is a guide. Before redistributing, match each version and file to its effective license, dependencies, notices, and terms of use. Separate code, weights, data, services, and assets. Preserve required attribution text. Mentioning external material here grants no license over it.

- [FFmpeg](https://ffmpeg.org/legal.html) licensing can change depending on build flags and linked libraries. Record `ffmpeg -version` output and check codecs before distributing.
- [Remotion](https://github.com/remotion-dev/remotion) publishes its own terms; verify intended use and organization size. [n8n](https://github.com/n8n-io/n8n) has specific terms requiring review before offering a service.
- [Blender](https://www.blender.org/about/), [Penpot](https://github.com/penpot/penpot), and [ERPNext](https://github.com/frappe/erpnext) have distinct licensing regimes. Keep integrations behind documented interfaces and exclude their binaries from distribution.
- [MCP](https://modelcontextprotocol.io/specification/latest) lets other processes or services expose tools. Inspect destination, scope, input data, and side effects; disable unneeded servers. Neither a manifest nor a signature guarantees safe behavior.
- Treat scripts, hooks, Markdown, notebooks, ComfyUI nodes, and Git trees as untrusted material. Review diffs and run only authorized code in an isolated environment. Check effective client permissions in [Claude](https://code.claude.com/docs/en/skills) before enabling an extension.
